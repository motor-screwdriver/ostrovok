"""Проверка карты шума измерениями: уровни за период и метрики согласия карта ↔ датчик.

Пороги «тихо» — те же, что у is_quiet в mcp_tools (odin_mcp/domain/noise.py): ночь Ln < 50, остальное < 55 дБ(A).
"""

import math
import statistics as st
from dataclasses import dataclass

QUIET_DB = {"ld": 55.0, "le": 55.0, "ln": 50.0, "lden": 55.0}
PERIODS = tuple(QUIET_DB)


def lden(ld: float, le: float, ln: float) -> float:
    """Lden по END 2002/49/EC с часами Испании: день 12 ч, вечер 4 ч (+5 дБ), ночь 8 ч (+10 дБ)."""
    return 10 * math.log10((12 * 10 ** (ld / 10) + 4 * 10 ** ((le + 5) / 10) + 8 * 10 ** ((ln + 10) / 10)) / 24)


@dataclass(frozen=True)
class Agreement:
    year: int
    period: str
    n: int
    bias_db: float  # карта − измерение; минус — карта занижает
    mae_db: float
    baseline_mae_db: float  # MAE константы «среднее по датчикам»: датчики стоят в шумных местах, разброс мал
    sd_db: float
    pearson: float
    spearman: float
    map_quiet: int  # станций, где карта обещает «тихо»
    false_quiet: int  # из них датчик намерил не тихо
    residual_p10: float  # измерение − карта: квантили для вероятности «тихо» по уровню карты
    residual_p50: float
    residual_p90: float


def _ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=xs.__getitem__)
    out = [0.0] * len(xs)
    for rank, i in enumerate(order):
        out[i] = float(rank)
    return out


def agreement(year: int, period: str, pairs: list[tuple[float, float]]) -> Agreement:
    """pairs — (измерено, по карте) по станциям; нужно ≥ 3 пары."""
    measured, mapped = [m for m, _ in pairs], [p for _, p in pairs]
    errors = [p - m for m, p in pairs]
    residuals = sorted(-e for e in errors)
    q = st.quantiles(residuals, n=10)
    limit = QUIET_DB[period]
    return Agreement(
        year, period, len(pairs), round(st.mean(errors), 2), round(st.mean(map(abs, errors)), 2),
        round(st.mean(abs(m - st.mean(measured)) for m in measured), 2),
        round(st.stdev(errors), 2), round(st.correlation(measured, mapped), 3),
        round(st.correlation(_ranks(measured), _ranks(mapped)), 3),
        sum(p < limit for p in mapped), sum(p < limit <= m for m, p in pairs),
        round(q[0], 2), round(st.median(residuals), 2), round(q[-1], 2),
    )  # fmt: skip
