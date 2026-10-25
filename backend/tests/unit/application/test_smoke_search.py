"""Smoke accepts honest empty search, but rejects protocol, partial-count and hard-filter regressions."""

import copy
import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from smoke_search import CONTROL_QUERY, QUERIES, inspect_response, run


def body(status=None, *, pending=False, group=False):
    data = {
        "query_id": "00000000-0000-0000-0000-000000000001",
        "parsed": {"must": [], "nice": [], "unmapped": []},
        "results": [],
        "needs_verification": [],
    }
    if status is None:
        return data
    conditions = [{"feature_code": "parking", "op": "eq", "value": True}]
    if group:
        conditions = [dict(c, feature_code=code, group="or1") for code in ("parking", "breakfast") for c in conditions]
    data["parsed"]["must"] = conditions
    matches = [
        {
            "feature_code": c["feature_code"],
            "status": status,
            "required": True,
            "observation_ids": ["independent-observation"] if status == "match" else [],
        }
        for c in conditions
    ]
    row = {"hotel": {"id": "fixture-hotel"}, "matches": matches}
    data["needs_verification" if pending else "results"] = [row]
    return data


def control():
    data = body()
    data["results"] = [{"hotel": {"id": "fixture-hotel"}, "matches": []}]
    return data


def test_empty_searches_pass_with_a_positive_data_control(capsys):
    assert run("http://fixture", lambda api, query, limit: control() if query == CONTROL_QUERY else body()) == 0
    assert "в основной выдаче 0" in capsys.readouterr().out


def test_always_empty_search_is_detected_even_when_json_is_valid(capsys):
    assert run("http://fixture", lambda *args: body()) == 1
    assert "контрольный поиск" in capsys.readouterr().err


def test_http_failure_is_not_mistaken_for_zero_results(capsys):
    def fetch(api, query, limit):
        if query == QUERIES[0]:
            raise HTTPError(api, 503, "unavailable", None, None)
        return control() if query == CONTROL_QUERY else body()

    assert run("http://fixture", fetch) == 1
    assert "503" in capsys.readouterr().err


@pytest.mark.parametrize("status", ["unknown", "conflict", "mismatch"])
def test_zero_matched_conditions_cannot_enter_results(status):
    with pytest.raises(ValueError, match="нет совпадений"):
        inspect_response(body(status), 5)


def test_or_group_requires_only_one_confirmed_alternative():
    data = body("match", group=True)
    data["results"][0]["matches"][1].update(status="mismatch", observation_ids=[])
    assert inspect_response(data, 5)[:2] == (1, 0)


def test_unknown_group_is_separate_but_known_violation_cannot_be_pending():
    assert inspect_response(body("unknown", pending=True), 5)[:2] == (0, 1)
    with pytest.raises(ValueError, match="классификация"):
        inspect_response(body("mismatch", pending=True), 5)


def test_duplicate_hotels_and_limits_are_checked():
    data = body("match")
    data["needs_verification"] = copy.deepcopy(data["results"])
    with pytest.raises(ValueError, match="повторяется"):
        inspect_response(data, 5)
    data = body("match")
    data["results"] *= 6
    with pytest.raises(ValueError, match="лимит"):
        inspect_response(data, 5)


def test_malformed_json_body_is_not_success(capsys):
    assert run("http://fixture", lambda *args: {}) == 1
    assert "ОШИБКА" in capsys.readouterr().err


def test_partial_results_are_validated_without_pretending_full_confirmation():
    data = body("match", group=True)
    for condition in data["parsed"]["must"]:
        condition.pop("group")
    result = data["results"][0]
    result.update(matched_count=1, total_conditions=2)
    result["matches"][1].update(status="mismatch", observation_ids=[])
    assert inspect_response(data, 5)[:2] == (1, 0)
    result["matched_count"] = 2
    with pytest.raises(ValueError, match="счётчик"):
        inspect_response(data, 5)


def test_unknown_hard_condition_keeps_a_partial_match_in_the_pending_group():
    data = body("match", group=True)
    for condition in data["parsed"]["must"]:
        condition.pop("group")
    data["parsed"]["must"][1]["hard"] = True
    result = data["results"][0]
    result["matches"][1].update(status="unknown", observation_ids=[])
    with pytest.raises(ValueError, match="hard-фильтр"):
        inspect_response(data, 5)
    data["needs_verification"] = data.pop("results")
    data["results"] = []
    assert inspect_response(data, 5)[:2] == (0, 1)
