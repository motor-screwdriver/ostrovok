"""Отбор выдуманных симулятором ответов: нет строки разметки → выдумка."""

from odin_agents.application.purge import SimAnswer, invented, unit_side
from odin_agents.infrastructure.files import LabelTruth


def ans(qid: str, code: str, side: str = "hotel", hotel: str = "h1") -> SimAnswer:
    return SimAnswer(qid, hotel, "u", code, side)


def test_only_answers_without_label_row_are_invented() -> None:
    truth = LabelTruth({("h1", "hotel", "pets_allowed"): True, ("h1", "W", "rooms_facing"): "501-510"})
    items = [
        ans("q1", "pets_allowed"),
        ans("q2", "pool"),
        ans("q3", "rooms_facing", "W"),
        ans("q4", "rooms_facing", "E"),
        ans("q5", "pets_allowed", hotel="h2"),
    ]

    assert [a.question_id for a in invented(items, truth)] == ["q2", "q4", "q5"]


def test_label_row_with_null_value_counts_as_no_truth() -> None:
    assert [a.question_id for a in invented([ans("q1", "pool")], LabelTruth({("h1", "hotel", "pool"): None}))] == ["q1"]


def test_unit_side_matches_simulator_key() -> None:
    assert (unit_side("facade", "W"), unit_side("hotel", None), unit_side(None, None)) == ("W", "hotel", "hotel")
