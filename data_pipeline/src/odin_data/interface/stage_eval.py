"""Этап eval: feature_values против data/labels/labels*.csv -> report.md + metrics.prom (точность — по independent)."""

import csv
from typing import Any

import psycopg
import structlog
import yaml

from odin_data.bootstrap import REPO_DIR, Settings
from odin_data.domain import evaluation as ev
from odin_data.domain import evaluation_report as rep
from odin_data.domain.labels import origin_of
from odin_data.infrastructure import db

log = structlog.get_logger()
LABEL_FILES = (
    "labels.csv",
    "labels_independent.csv",
)  # второй файл — независимые метки (ключи могут совпадать с первым)
SQL = """SELECT h.id::text, COALESCE(u.facade_side, 'hotel'), fv.value, fv.status
         FROM units u JOIN hotels h ON h.id = u.hotel_id
         JOIN feature_values fv ON fv.unit_id = u.id AND fv.feature_code = %s"""


def _tolerance(code: str) -> float:
    path = REPO_DIR / "catalog" / "features" / f"{code}.yaml"
    if not path.exists():
        return 0.0
    return float((yaml.safe_load(path.read_text(encoding="utf-8")).get("value_schema") or {}).get("tolerance") or 0)


def read_rows(labels_dir: Any) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for name in LABEL_FILES:
        path = labels_dir / name
        if path.exists():
            with path.open(encoding="utf-8") as fh:
                rows += [{**r, "origin": r.get("origin") or origin_of(r["label_source"])} for r in csv.DictReader(fh)]
    return rows


def _lookup(values: dict[tuple[str, str], tuple[Any, str]], hotel: str, unit: str) -> tuple[Any, str | None]:
    """unit = any: «хотя бы у одного фасада true» по известным значениям фасадов отеля (вид на море из карточки)."""
    if unit != "any":
        return values.get((hotel, unit), (None, None))
    known = [v for (h, u), (v, st) in values.items() if h == hotel and u != "hotel" and st == "known"]
    return (any(v is True for v in known), "known") if known else (None, None)


def _items(conn: psycopg.Connection[Any], rows: list[dict[str, str]]) -> list[ev.Item]:
    cache: dict[str, dict[tuple[str, str], tuple[Any, str]]] = {}
    items = []
    for r in rows:
        code = r["feature_code"]
        if code not in cache:
            cache[code] = {(h, u): (v, st) for h, u, v, st in conn.execute(SQL, (code,)).fetchall()}
        value, status = _lookup(cache[code], r["hotel_id"], r["unit"])
        verified = r["needs_human_check"] == "false"
        items.append(ev.Item(code, verified, r["true_value"], value, status, _tolerance(code), r["origin"]))
    return items


def run_eval(s: Settings) -> None:
    rows = read_rows(s.labels_dir)
    with db.connect(s.database_url) as conn:
        items = _items(conn, rows)
        row = conn.execute(
            "SELECT (SELECT count(DISTINCT (unit_id, feature_code)) FROM hotelier_questions), "
            "(SELECT count(*) FROM feature_values)"
        ).fetchone()
        questions, pairs = (int(row[0]), int(row[1])) if row else (0, 0)
    total = ev.compute(items, questions, len({r["hotel_id"] for r in rows}), pairs)
    origins = ev.by_origin(items)
    (s.labels_dir / "report.md").write_text(rep.report_md(total, origins, ev.per_feature(items)), encoding="utf-8")
    (s.labels_dir / "metrics.prom").write_text(rep.prom_text(total, origins), encoding="utf-8")
    ind = origins["independent"]
    log.info(
        "eval_done",
        labels=total.labels,
        coverage=total.coverage,
        independent=ind.labels,
        accuracy_independent=ind.accuracy,
    )
