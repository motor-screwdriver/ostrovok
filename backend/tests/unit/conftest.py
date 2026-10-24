from pathlib import Path

import pytest
from odin_common.catalog import load_catalog

from odin_api.domain.districts import with_aliases
from odin_api.domain.entries import to_entry
from odin_api.domain.models import CatalogEntry, District

CATALOG_DIR = next(
    p / "catalog" / "features" for p in Path(__file__).resolve().parents if (p / "catalog" / "features").is_dir()
)
# Тесты привязаны к вертикальному срезу, а не к росту каталога: остальные признаки меняют разбор запросов
SLICE = {"sea_view", "sunset_view", "quiet_side", "walk_to_beach", "air_quality", "pets_allowed"}


@pytest.fixture(scope="session")
def catalog() -> list[CatalogEntry]:
    return [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(CATALOG_DIR) if s.code in SLICE]


@pytest.fixture(scope="session")
def districts() -> list[District]:
    return with_aliases(
        [District("d:01", "Ciutat Vella"), District("d:06", "Gràcia"), District("b:01", "la Barceloneta")]
    )


@pytest.fixture(scope="session")
def full_catalog() -> list[CatalogEntry]:
    return [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(CATALOG_DIR)]
