from fakes import FakeCatalogStore

from odin_api.application.catalog import CatalogService
from odin_api.domain.models import Match, Ranked


async def test_research_caps_hotels_and_pairs_and_includes_stale_conflict_without_observations():
    store = FakeCatalogStore({})
    matches = (
        Match("a", "unknown", True),
        Match("b", "conflict", True),
        Match("c", "match", True, details={"knowledge_status": "stale"}),
        Match("d", "match", True),
    )
    ranked = [Ranked(f"h{i}", "Fixture", 0, matches) for i in range(30)]
    await CatalogService(store).research_missing(ranked)
    assert len(store.missing) == 15
    assert {hid for hid, _ in store.missing} == {f"h{i}" for i in range(5)}
    assert {code for _, code in store.missing} == {"a", "b", "c"}
