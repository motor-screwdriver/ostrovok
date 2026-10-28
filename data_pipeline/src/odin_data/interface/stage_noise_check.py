"""Этап noise_check: карта шума фасадов (2017) против сети датчиков шума Барселоны — доказательство точности.

Датчик сравнивается с самым громким фасадом карты в MATCH_M м. Годы: 2017 (год карты) и 2023 (свежий контроль).
Выход: city_points dataset=noise_sensor (станция × год: измерено и по карте) — для дашборда и карты;
data/labels/noise_check.md и noise_check.prom — сводка (смещение, MAE, корреляции, ложная «тишина»).
"""

from typing import Any

import pyproj
import shapely
import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.noise_check import PERIODS, Agreement, agreement
from odin_data.infrastructure import db, noise, noise_sensors

log = structlog.get_logger()
MATCH_M = 15.0  # 15 м: фасад той же улицы; на 25–40 м корреляция падает — попадают соседние улицы и дворы
DATASET = "noise_sensor"
TO_UTM = pyproj.Transformer.from_crs(4326, 25831, always_xy=True)


def noise_check(s: Settings) -> None:
    cache, gpkg = s.cache_dir / "noise_sensors", s.cache_dir / "noise" / "facanes.gpkg"
    if not gpkg.exists():
        raise SystemExit(f"нет {gpkg}: сначала карта шума фасадов (этап noise)")
    stations = noise_sensors.stations(cache)
    rows, summary = [], []
    for year in noise_sensors.HALF_YEARS:
        checked = _check_year(stations, noise_sensors.yearly_levels(cache, year), gpkg)
        rows += [_row(year, st, measured, mapped) for st, measured, mapped in checked]
        for period in PERIODS:
            pairs = [(m[period], p[period]) for _, m, p in checked if period in p]
            summary.append(agreement(year, period, pairs))
    with db.connect(s.database_url) as conn:
        db.replace_rows(conn, "city_points", ("dataset", "id", "name", "props", "geom"), rows, "dataset = %s",
                        (DATASET,))  # fmt: skip
        conn.commit()
    (s.labels_dir / "noise_check.md").write_text(report_md(summary), encoding="utf-8")
    (s.labels_dir / "noise_check.prom").write_text(prom_text(summary), encoding="utf-8")
    log.info("noise_check_done", stations=len(rows), **{f"mae_lden_{a.year}": a.mae_db for a in summary
                                                        if a.period == "lden"})  # fmt: skip


def _check_year(stations: dict[str, Any], levels: dict[str, dict[str, float]], gpkg: Any) -> list[tuple[Any, ...]]:
    out = []
    for sid, measured in levels.items():
        if st := stations.get(sid):
            x, y = TO_UTM.transform(st.lon, st.lat)
            if mapped := noise.loudest_near(gpkg, x, y, MATCH_M):
                out.append((st, measured, mapped))
    return out


def _row(year: int, st: Any, measured: dict[str, float], mapped: dict[str, float]) -> tuple[Any, ...]:
    x, y = TO_UTM.transform(st.lon, st.lat)
    props = {"year": year, "kind": st.kind, "hours": measured["hours"],
             **{p: round(measured[p], 1) for p in PERIODS}, **{f"map_{p}": v for p, v in mapped.items()}}  # fmt: skip
    return DATASET, f"{st.id}:{year}", st.address, db.jdump(props), db.ewkb(shapely.Point(x, y))


COLUMNS = ("год", "период", "станций", "смещение карты, дБ", "MAE, дБ", "MAE константы, дБ", "σ, дБ", "r Пирсона",
           "ρ Спирмена", "карта «тихо»", "из них шумно", "остаток p10/p50/p90")  # fmt: skip


def _cells(a: Agreement) -> list[str]:
    return [str(a.year), a.period, str(a.n), f"{a.bias_db:+.1f}", f"{a.mae_db:.1f}", f"{a.baseline_mae_db:.1f}",
            f"{a.sd_db:.1f}", f"{a.pearson:.2f}", f"{a.spearman:.2f}", str(a.map_quiet), str(a.false_quiet),
            f"{a.residual_p10:+.1f} / {a.residual_p50:+.1f} / {a.residual_p90:+.1f}"]  # fmt: skip


def report_md(summary: list[Agreement]) -> str:
    rows = [COLUMNS, ["---"] * len(COLUMNS), *map(_cells, summary)]
    table = "\n".join("| " + " | ".join(r) + " |" for r in rows)
    return (
        "# Карта шума против датчиков\n\nСтратегическая карта шума Барселоны по фасадам (2017) сверена с почасовыми "
        "измерениями городской сети датчиков (Open Data BCN). Датчик ↔ самый громкий фасад карты в "
        f"{MATCH_M:.0f} м; станции с ≥ {noise_sensors.MIN_HOURS} ч данных за год. Смещение = карта − датчик, "
        "остаток = датчик − карта.\n\n" + table + "\n"
    )


def prom_text(summary: list[Agreement]) -> str:
    metrics = ("n", "bias_db", "mae_db", "baseline_mae_db", "sd_db", "pearson", "spearman", "map_quiet", "false_quiet")
    out = []
    for name in metrics:
        out.append(f"# TYPE odin_noise_check_{name} gauge")
        out += [f'odin_noise_check_{name}{{year="{a.year}",period="{a.period}"}} {getattr(a, name)}' for a in summary]
    return "\n".join(out) + "\n"
