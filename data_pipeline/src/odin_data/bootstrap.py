"""Настройки пайплайна (env поверх умолчаний) — composition root."""

import os
from dataclasses import dataclass, field
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parents[2]
REPO_DIR = MODULE_DIR.parent


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass(frozen=True)
class Settings:
    # bbox муниципалитета Барселона (Catastro ATOM) + запас ~2 км; lon_min, lat_min, lon_max, lat_max
    bbox: tuple[float, float, float, float] = (2.03, 41.30, 2.25, 41.49)
    database_url: str = field(
        default_factory=lambda: _env("DATABASE_URL", "postgresql://odin:odin@localhost:55432/odin").replace(
            "+asyncpg", ""
        )
    )
    cache_dir: Path = field(default_factory=lambda: Path(_env("ODIN_DATA_CACHE", str(MODULE_DIR / ".cache"))))
    data_dir: Path = field(default_factory=lambda: Path(_env("ODIN_DATA_DIR", str(REPO_DIR / "data"))))
    sources_dir: Path = MODULE_DIR / "sources"
    # размер демо-выборки (раньше было 50, в живом срезе 200)
    hotel_limit: int = field(default_factory=lambda: int(_env("HOTEL_LIMIT", "200")))
    buffer_m: float = field(default_factory=lambda: float(_env("BUFFER_M", "500")))
    db_container: str = field(default_factory=lambda: _env("DB_CONTAINER", "odin-dev-db"))
    # Flickr API для этапа media_extra (бесплатный некоммерческий ключ); пусто — источник пропускается
    flickr_api_key: str = field(default_factory=lambda: _env("FLICKR_API_KEY", ""))
    # какие источники перезаливает media_extra (через запятую): ostrovok, website, openverse, flickr
    media_extra_sources: frozenset[str] = field(
        default_factory=lambda: frozenset(_env("MEDIA_EXTRA_SOURCES", "ostrovok,website,openverse,flickr").split(","))
    )

    @property
    def demo_dir(self) -> Path:
        return self.data_dir / "demo"

    @property
    def labels_dir(self) -> Path:
        return self.data_dir / "labels"
