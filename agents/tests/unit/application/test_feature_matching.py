from fakes import spec_of
from odin_common.catalog import FeatureSpec

from odin_agents.application.new_feature import find_duplicate


def stroller():
    data = spec_of("breakfast").model_dump(mode="json")
    data.update(
        code="stroller_storage_room",
        title_ru="Наличие запираемой комнаты для хранения детских колясок",
        description_ru="Есть ли отдельная запираемая комната для хранения детских колясок",
        tool_hints=[],
        query={"synonyms_ru": ["детские коляски", "коляски"], "default_op": "eq", "default_value": True},
    )
    return FeatureSpec.model_validate(data)


def test_creation_reuses_complete_equivalent_clause_before_authoring():
    spec = stroller()
    found = find_duplicate(None, "Есть ли в отеле отдельная запираемая комната для хранения детских колясок?", [spec])
    assert found is spec


def test_extra_conditions_are_not_claimed_equivalent():
    spec = stroller()
    assert find_duplicate(None, "Бесплатная запираемая комната для хранения детских колясок", [spec]) is None
