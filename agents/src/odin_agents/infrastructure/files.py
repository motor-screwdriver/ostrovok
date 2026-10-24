"""Файловые данные: доверие, каталог признаков, лексикон, каталог MCP-инструментов, скрытая «правда» разметки."""

import csv
from pathlib import Path
from typing import Any

import yaml
from odin_common.catalog import FeatureSpec, load_catalog
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_agents.application.toolcat import ToolCatalog
from odin_agents.domain.fold import Scalar
from odin_agents.domain.trust import Trust


def load_trust(catalog_dir: Path) -> Trust:
    return Trust.from_dict(yaml.safe_load((catalog_dir / "trust.yaml").read_text(encoding="utf-8")))


def load_specs(catalog_dir: Path) -> list[FeatureSpec]:
    return load_catalog(catalog_dir / "features")


def load_lexicon(catalog_dir: Path) -> list[dict[str, Any]]:
    path = catalog_dir / "lexicon.yaml"
    return list(yaml.safe_load(path.read_text(encoding="utf-8")) or []) if path.exists() else []


def load_tools(contracts_dir: Path) -> ToolCatalog:
    return ToolCatalog(yaml.safe_load((contracts_dir / "mcp-tools.yaml").read_text(encoding="utf-8")))


def parse_scalar(raw: str | None) -> Scalar:
    if raw is None or raw.strip() == "":
        return None
    low = raw.strip().lower()
    if low in ("true", "false"):
        return low == "true"
    try:
        return float(raw) if "." in raw else int(raw)
    except ValueError:
        return raw.strip().strip('"')


class LabelTruth:
    """Скрытая правда симулятора: (hotel_id, unit, feature_code) → значение. Нет строки → (False, None)."""

    def __init__(self, rows: dict[tuple[str, str, str], Scalar] | None = None) -> None:
        self.rows = rows or {}

    def truth(self, hotel_id: str, unit: str, feature_code: str) -> tuple[bool, Scalar]:
        key = (hotel_id, unit, feature_code)
        return (key in self.rows, self.rows.get(key))

    @classmethod
    def from_csv(cls, path: Path) -> "LabelTruth":
        with path.open(encoding="utf-8", newline="") as f:
            return cls(
                {
                    (r["hotel_id"], r["unit"], r["feature_code"]): parse_scalar(r["true_value"])
                    for r in csv.DictReader(f)
                }
            )

    @classmethod
    async def load(cls, path: Path, engine: AsyncEngine) -> "LabelTruth":
        """labels.csv, если есть; иначе таблица labels (её наполняет data-пайплайн)."""
        if path.exists():
            return cls.from_csv(path)
        async with engine.connect() as conn:
            rows = (await conn.execute(text("SELECT hotel_id::text, unit, feature_code, true_value FROM labels"))).all()
        return cls({(r[0], r[1], r[2]): r[3] for r in rows})
