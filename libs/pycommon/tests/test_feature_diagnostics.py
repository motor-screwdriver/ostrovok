import json

from pydantic import ValidationError

from odin_common.catalog import FeatureSpec
from odin_common.llm.diagnostics import validation_diagnostic
from odin_common.llm.validation import parse_json


def test_pydantic_diagnostics_omit_input_and_bound_size():
    try:
        FeatureSpec.model_validate({"code": "sk-supersecret", "title_ru": "private input"})
    except ValidationError as exc:
        diagnostic = validation_diagnostic(exc)
    shown = json.dumps(diagnostic)
    assert diagnostic["stage"] == "pydantic"
    assert "supersecret" not in shown and "private input" not in shown and "input" not in shown
    assert len(shown) < 1600


def test_json_and_schema_failures_are_distinct_from_api_unavailability():
    for response, stage in [("not-json", "json"), ('{"value":"secret"}', "json_schema")]:
        try:
            parse_json(response, {"type": "object", "properties": {"value": {"type": "number"}}})
        except Exception as exc:
            diagnostic = validation_diagnostic(exc)
        assert diagnostic["stage"] == stage
        assert "secret" not in json.dumps(diagnostic)
