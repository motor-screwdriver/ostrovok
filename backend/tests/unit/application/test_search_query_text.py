"""Исходная фраза гостя не должна подменяться терминами действующего каталога."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

from odin_api.application.search import SearchService
from odin_api.domain.models import CatalogEntry, ParsedQuery


async def test_parse_keeps_unknown_phrase_for_feature_authoring() -> None:
    query = "у бара с виниловыми пластинками"
    parsed = ParsedQuery(unmapped=[query], parsed_by="rules")
    qu = SimpleNamespace(parse=AsyncMock(return_value=(parsed, [])))
    store = SimpleNamespace(districts=AsyncMock(return_value=[]))
    service = SearchService(store, None, qu, None, None)
    entries = [CatalogEntry("sea_view", "Вид на море", synonyms=("море",))]

    actual, _, _, decision = await service._parse(query, entries)

    assert actual == query
    assert decision == "allowed"
    qu.parse.assert_awaited_once_with(query, entries, [])
