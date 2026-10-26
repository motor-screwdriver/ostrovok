"""Разбор составных признаков в выдаче: сценарий показан живыми частями."""

import pytest
from helpers import H1

pytestmark = pytest.mark.integration


async def search(client, query, **kw):
    r = await client.post("/api/v1/search", json={"query": query, **kw})
    assert r.status_code == 200, r.text
    return r.json()


async def test_search_scenario_match_breaks_composite_into_live_parts(client):
    body = await search(client, "семейный отдых")

    h1 = next(r for r in body["results"] if r["hotel"]["id"] == H1)
    scenario = next(m for m in h1["matches"] if m["feature_code"] == "family_quiet")
    assert scenario["status"] == "match"
    parts = {p["feature_code"]: p for p in scenario["parts"]}
    assert parts["quiet_side"]["value"] is True and parts["quiet_side"]["unit_label"] == "западный фасад"
    assert parts["kids_playground"]["value"] == 150  # метры, а не boolean — схема части из каталога
    # часть без данных не пропадает — сценарий разобран целиком, пробел виден
    assert parts["pediatric_hospital"]["status"] == "unknown"
    plain = next(m for m in h1["matches"] if m["feature_code"] != "family_quiet") if len(h1["matches"]) > 1 else None
    if plain:
        assert "parts" not in plain  # разбор — только у составных
