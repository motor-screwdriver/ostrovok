"""Сведение отелей из Open Data BCN, OSM, Overture и реестра туризма в единый список."""

import uuid
from dataclasses import dataclass, field

from odin_data.domain.hotel_quality import Entry
from odin_data.domain.matching import Candidate, Match, match_by_address, match_points

NAMESPACE = uuid.UUID("6f0f3a52-8d2e-4b8e-9a51-0d1b5e0a0001")


@dataclass
class MergedHotel:
    master: Candidate
    links: list[Match] = field(default_factory=list)

    @property
    def key(self) -> str:
        code = self.registry_code
        return f"registry:{code}" if code else f"{self.master.source}:{self.master.source_id}"

    @property
    def hotel_id(self) -> uuid.UUID:
        return uuid.uuid5(NAMESPACE, self.key)

    @property
    def registry_code(self) -> str | None:
        for link in self.links:
            if link.candidate.source == "tourism_registry":
                return link.candidate.source_id
        code = self.master.raw.get("registry_code")
        return str(code) if code else None

    def link(self, source: str) -> Candidate | None:
        if self.master.source == source:
            return self.master
        return next((m.candidate for m in self.links if m.candidate.source == source), None)

    @property
    def sources(self) -> set[str]:
        return {self.master.source} | {m.candidate.source for m in self.links}

    @property
    def entry(self) -> Entry:
        """Вид для проверки качества (дубликаты / не-отели)."""
        reg, osm, m = self.link("tourism_registry"), self.link("osm"), self.master
        tags: dict[str, str] = osm.raw.get("tags", {}) if osm else {}
        places = str(reg.raw.get("total_places")) if reg else ""
        return Entry(
            self.key, m.name, m.x, m.y, m.address_key or (osm.address_key if osm else None),
            reg.source_id if reg else None, int(places) if places.isdigit() else None,
            reg.raw.get("modalitat") if reg else None, "bcn_hotels" in self.sources, len(self.sources),
            bool(m.raw.get("website") or tags.get("website")), "stars" in tags,
        )  # fmt: skip


def merge_hotels(
    bcn: list[Candidate], osm: list[Candidate], overture: list[Candidate], registry: list[Candidate]
) -> list[MergedHotel]:
    hotels = [MergedHotel(c) for c in bcn]
    for mi, match in match_points([h.master for h in hotels], osm).items():
        hotels[mi].links.append(match)
    matched_osm = {m.candidate.source_id for h in hotels for m in h.links}
    hotels += [MergedHotel(c) for c in osm if c.source_id not in matched_osm]
    for mi, match in match_points([h.master for h in hotels], overture).items():
        hotels[mi].links.append(match)
    _link_registry(hotels, registry)
    return hotels


def _link_registry(hotels: list[MergedHotel], registry: list[Candidate]) -> None:
    by_code = {c.source_id: c for c in registry}
    used: set[str] = set()
    for h in hotels:
        code = h.master.raw.get("registry_code")
        if code and code in by_code:
            h.links.append(Match(by_code[code], None, 1.0))
            used.add(code)
    rest_hotels = [h for h in hotels if not h.registry_code]
    rest_registry = [c for c in registry if c.source_id not in used]
    masters = [_with_osm_address(h) for h in rest_hotels]
    for mi, match in match_by_address(masters, rest_registry).items():
        rest_hotels[mi].links.append(match)


def _with_osm_address(h: MergedHotel) -> Candidate:
    osm = h.link("osm")
    if h.master.address_key or osm is None:
        return h.master
    return Candidate(h.master.source, h.master.source_id, h.master.name, h.master.x, h.master.y, osm.address_key)
