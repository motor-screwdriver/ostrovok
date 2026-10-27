"""CLI: python -m odin_data <stage> [stage ...]. Этапы идемпотентны."""

import sys
from collections.abc import Callable

import structlog

from odin_data.bootstrap import Settings
from odin_data.interface import (
    stage_buildings,
    stage_city,
    stage_city_extra,
    stage_dsm,
    stage_dump,
    stage_eval,
    stage_files,
    stage_hotels,
    stage_labels,
    stage_media,
    stage_media_extra,
    stage_noise,
    stage_noise_check,
    stage_overture,
    stage_quality,
    stage_review_noise,
)

log = structlog.get_logger()
STAGES: dict[str, Callable[[Settings], None]] = {
    "download": stage_files.fetch,
    "clip": stage_files.clip,
    "osm": stage_files.osm_features,
    "trees": stage_files.trees,
    "dump": stage_dump.dump,
    "tiles": stage_files.tiles,
    "districts": stage_hotels.districts,
    "hotels": stage_hotels.hotels,
    "buildings": stage_buildings.buildings,
    "units": stage_buildings.units,
    "noise": stage_noise.noise_facades,
    "dsm": stage_dsm.rasters,
    "hgt": stage_dsm.hgt,
    "eval": stage_eval.run_eval,
    "labels": stage_labels.labels,
    "city": stage_city.layers,
    "hut": stage_city.hut,
    "city_extra": stage_city_extra.layers,
    "registry": stage_quality.registry,
    "flags": stage_quality.flags,
    "describe": stage_quality.descriptions,
    "websites": stage_quality.websites,
    "media": stage_media.media,
    "media_extra": stage_media_extra.media_extra,
    "media_nearby": stage_media.media_nearby,
    "noise_check": stage_noise_check.noise_check,
    "review_noise": stage_review_noise.review_noise,
    "overture": stage_overture.places,
}
# load: БД с нуля до юнитов и слоёв; all: плюс растры, фото, разметка и тайлы. После all — засев агентов
# (`make seed`), затем eval и dump: им нужны feature_values (см. data_pipeline/AGENTS.md, «Воспроизведение демо»).
GROUPS = {
    "load": ["osm", "districts", "hotels", "flags", "buildings", "units", "noise", "city", "overture", "describe"],
    "all": ["download", "clip", "load", "dsm", "hgt", "media", "media_nearby", "labels", "tiles"],
}


def expand(names: list[str]) -> list[str]:
    out: list[str] = []
    for n in names:
        out += expand(GROUPS[n]) if n in GROUPS else [n]
    return out


def main(argv: list[str] | None = None) -> int:
    names = expand(argv if argv is not None else sys.argv[1:])
    unknown = [n for n in names if n not in STAGES]
    if unknown or not names:
        print(f"этапы: {', '.join([*STAGES, *GROUPS])}; неизвестно: {unknown}", file=sys.stderr)
        return 2
    s = Settings()
    for n in names:
        log.info("stage_start", stage=n)
        STAGES[n](s)
    return 0
