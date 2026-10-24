import pytest

from odin_data.domain import evaluation as ev
from odin_data.domain import evaluation_report as rep


def item(
    truth: str,
    value: object,
    status: str | None = "known",
    verified: bool = True,
    tol: float = 0.0,
    origin: str = "same_source",
) -> ev.Item:
    return ev.Item("f", verified, truth, value, status, tol, origin)


@pytest.mark.parametrize(
    ("truth", "value", "tol", "ok"),
    [
        ("true", True, 0, True),
        ("true", False, 0, False),
        ("false", False, 0, True),
        ("30", 32, 3, True),
        ("30", 34, 3, False),
        ("4", 4, 0, True),
        ("W", "W", 0, True),
    ],
)
def test_is_correct_respects_type_and_tolerance(truth: str, value: object, tol: float, ok: bool) -> None:
    assert ev.is_correct(item(truth, value, tol=tol)) is ok


def test_unverified_numeric_estimate_gets_relative_tolerance() -> None:
    assert ev.is_correct(item("50", 58, verified=False, tol=3))  # 20% от 50 = 10
    assert not ev.is_correct(item("50", 61, verified=False, tol=3))
    assert not ev.is_correct(item("50", 58, verified=True, tol=3))  # официальная метка — только допуск признака


def test_independent_integer_labels_allow_one_floor_of_slack() -> None:
    assert ev.is_correct(item("26", 27, origin="independent"))
    assert not ev.is_correct(item("26", 28, origin="independent"))
    assert not ev.is_correct(item("26", 27, origin="same_source"))


def test_compute_counts_only_known_values_as_covered() -> None:
    items = [item("true", True), item("true", False), item("true", None, status=None), item("true", None, "unknown")]

    m = ev.compute(items, questions=1, hotels=2)

    assert (m.labels, m.covered, m.correct) == (4, 2, 1)
    assert m.coverage == 0.5 and m.accuracy == 0.5


def test_by_origin_never_mixes_kinds() -> None:
    items = [item("true", True, origin="same_source"), item("true", False, origin="independent")]

    got = ev.by_origin(items)

    assert got["same_source"].accuracy == 1.0 and got["independent"].accuracy == 0.0
    assert got["estimate"].labels == 0 and got["synthetic"].labels == 0


def test_wilson_interval_is_wide_for_tiny_samples() -> None:
    lo, hi = ev.wilson(8, 8)

    assert lo < 0.7 and hi == 1.0
    assert ev.wilson(0, 0) == (0.0, 1.0)


def test_compute_with_nothing_computed_reports_zeros_not_errors() -> None:
    m = ev.compute([item("true", None, status=None)], 0, 1)

    assert (m.coverage, m.accuracy, m.conflict_share, m.question_share) == (0.0, 0.0, 0.0, 0.0)


def test_prom_accuracy_is_labelled_by_kind_and_nan_without_independent_labels() -> None:
    items = [item("true", True, origin="same_source")]

    text = rep.prom_text(ev.compute(items, 0, 1), ev.by_origin(items))

    assert 'odin_eval_accuracy_ratio{kind="same_source"} 1.0' in text
    assert 'odin_eval_accuracy_ratio{kind="independent"} NaN' in text
    assert "odin_eval_verified_accuracy_ratio" not in text


def test_report_states_how_few_independent_labels_there_are() -> None:
    items = [item("5", 5, origin="independent")] + [item("true", True, origin="same_source") for _ in range(9)]

    text = rep.report_md(ev.compute(items, 0, 1), ev.by_origin(items), ev.per_feature(items))

    assert "Независимых меток: **1** из 10" in text and "Почему независимых меток мало" in text


def test_report_without_independent_labels_says_accuracy_is_not_measured() -> None:
    items = [item("true", True)]

    text = rep.report_md(ev.compute(items, 0, 1), ev.by_origin(items), ev.per_feature(items))

    assert "не измерена" in text
