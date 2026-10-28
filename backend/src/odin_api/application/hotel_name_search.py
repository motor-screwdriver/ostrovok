"""Поиск отеля по названию: «W Barcelona» — это запрос про конкретный отель, а не про признаки."""

from odin_api.application.ports import SearchStore
from odin_api.domain.hotel_names import explained, name_hits
from odin_api.domain.models import ParsedQuery


async def by_hotel_name(
    store: SearchStore, parsed: ParsedQuery, query: str, decision: str
) -> tuple[list[str] | None, str | None]:
    """(ids найденных отелей, фраза для объяснения). Название объясняет unmapped-фрагмент:
    он уходит из заявок на новый признак, а выдача сужается до найденных отелей."""
    if decision != "allowed":
        return None, None
    fragments = parsed.unmapped or ([query] if not parsed.conditions() and not parsed.location else [])
    for fragment in fragments:
        hits = name_hits(fragment, await store.hotel_names())
        if not hits:
            continue
        parsed.unmapped = explained(parsed.unmapped, fragment)
        found = f"Найдено отелей по названию: {len(hits)}." if len(hits) > 1 else "Отель найден по названию."
        return hits, found
    return None, None
