"""Фильтр контракта {layer, kind, tags, category} → SQL по слою. Значения — только параметрами."""

from dataclasses import dataclass, field
from typing import Any

from odin_mcp.domain.model import ToolFailure

POINT = "ST_SetSRID(ST_MakePoint(:x, :y), 25831)"


@dataclass(frozen=True)
class Layer:
    table: str  # FROM ... t
    id_sql: str
    name_sql: str
    tags_sql: str
    kind_sql: str
    where: list[str]
    params: dict[str, Any] = field(default_factory=dict)

    @property
    def where_sql(self) -> str:
        return " AND ".join(self.where) if self.where else "TRUE"


def _tag_conditions(tags_sql: str, tags: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    where: list[str] = []
    params: dict[str, Any] = {}
    for i, (key, want) in enumerate(sorted(tags.items())):
        params[f"tk{i}"] = str(key)
        if want == "*":
            where.append(f"jsonb_exists({tags_sql}, CAST(:tk{i} AS text))")
        elif isinstance(want, list):
            params[f"tv{i}"] = [str(v) for v in want]
            where.append(f"({tags_sql} ->> CAST(:tk{i} AS text)) = ANY(CAST(:tv{i} AS text[]))")
        else:
            params[f"tv{i}"] = str(want)
            where.append(f"({tags_sql} ->> CAST(:tk{i} AS text)) = CAST(:tv{i} AS text)")
    return where, params


def compile_filter(flt: dict[str, Any]) -> Layer:
    layer = str(flt.get("layer", ""))
    tags = flt.get("tags") or {}
    if not isinstance(tags, dict):
        raise ToolFailure("invalid_input", "filter.tags: ожидается объект")
    if layer == "osm":
        layer_obj = Layer("osm_features", "(t.osm_type || '/' || t.osm_id)", "t.name", "t.tags", "t.kind", [])
        if flt.get("kind"):
            layer_obj.where.append("t.kind = :kind")
            layer_obj.params["kind"] = str(flt["kind"])
    elif layer == "overture":
        tags_sql = "(t.raw || jsonb_build_object('category', t.category, 'website', t.website))"
        layer_obj = Layer("overture_places", "t.id", "t.name", tags_sql, "t.category", [])
        if flt.get("category"):
            layer_obj.where.append("t.category = :category")
            layer_obj.params["category"] = str(flt["category"])
    elif layer.startswith("city:") and len(layer) > 5:
        tags_sql = "(t.props || jsonb_build_object('_valid_from', t.valid_from, '_valid_to', t.valid_to))"
        layer_obj = Layer(
            "city_points", "t.id", "t.name", tags_sql, "t.dataset", ["t.dataset = :dataset"], {"dataset": layer[5:]}
        )
    else:
        raise ToolFailure("invalid_input", f"filter.layer: osm | overture | city:<dataset>, получено {layer!r}")
    where, params = _tag_conditions(layer_obj.tags_sql, tags)
    return Layer(
        layer_obj.table,
        layer_obj.id_sql,
        layer_obj.name_sql,
        layer_obj.tags_sql,
        layer_obj.kind_sql,
        layer_obj.where + where,
        layer_obj.params | params,
    )
