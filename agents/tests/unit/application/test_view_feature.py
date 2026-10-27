"""«Вид на <ориентир>» без LLM: признак view.visibility с именем ориентира для поиска в Wikidata."""

from datetime import UTC, datetime

from fakes import FakeMcp, make_ctx
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

from odin_agents.application.new_feature import author_spec, validate_spec
from odin_agents.application.view_feature import landmark_name


def test_landmark_name_only_for_proper_names() -> None:
    assert landmark_name("вид на Torre Glòries из номера, тихо") == "Torre Glòries"
    assert landmark_name("с видом на Камп Ноу") == "Камп Ноу"
    assert landmark_name("view of the W Barcelona") == "W Barcelona"
    assert landmark_name("с видом на torre glories") == "Torre Glories"  # текст поиска нормализован
    assert landmark_name("вид на море") is None and landmark_name("вид на закат") is None
    assert landmark_name("вид на что-нибудь красивое") is None  # не имя собственное


async def test_without_llm_view_phrase_becomes_landmark_visibility_feature() -> None:
    ctx = make_ctx(None, FakeMcp(), FixedClock(datetime(2026, 10, 1, tzinfo=UTC)), FakeLLM({}))

    spec, by = await author_spec(ctx, "вид на Torre Glòries")

    assert by == "view" and spec is not None and spec.level == "facade"
    hint = spec.tool_hints[0]
    assert (hint.tool, hint.args["target"], hint.args["landmark"]) == ("view.visibility", "landmark", "Torre Glòries")
    assert validate_spec(spec, ctx) == [] and spec.code.startswith("view_torre_gl")
