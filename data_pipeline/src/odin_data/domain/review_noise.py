"""Карта шума против опыта гостей: жалобы на шум в отзывах Островка у громких и тихих по карте отелей.

Жалоба — предложение со словом о шуме без отрицания («шумно», но не «шума не слышно», «хорошая шумоизоляция»).
Уличная жалоба упоминает улицу/окна/ночную жизнь, внутренняя — соседей/стены/коридор. Карта считает транспорт и
улицу, поэтому уличных жалоб у громких отелей должно быть больше, а внутренних — столько же (отрицательный контроль).
Отзывы одного отеля зависимы, поэтому интервал — бутстрэп по отелям, p — перестановка Ln между отелями.
"""

import random
import re
from dataclasses import dataclass
from typing import Any

LOUD_LN_DB = 65.0  # граница «громко ночью» (Ln, дБ) — верхняя полоса карты, где жалоб заметно больше
COMPLAINT = re.compile(r"шумн|шум[ау]?\b|шумом|слышн|громк|не выспа|шумоизол|тонкие стен|окна не спаса|беруш", re.I)
NEGATED = re.compile(
    r"хорош\w* шумоизол|отличн\w* шумоизол|тих|тишин|без шума|ничего|не опаса"
    r"|\bне\b[^,;]{0,25}(шум|слышн)|(шум|слышн)\w*[^,;]{0,20}\b(не|нет)\b",
    re.I,
)
STREET = re.compile(
    r"улиц|окн|ночь|ночью|клуб|бар|рамбл|машин|транспорт|метро|турист|гуля|молод|музык|балкон|площад", re.I
)
INNER = re.compile(r"сосед|стен|коридор|двер|трубы|лифт|уборщ|ресепш|рецепш|персонал|кондиционер", re.I)
SEED, RESAMPLES = 7, 4000


def complaint_kinds(text: str) -> tuple[bool, bool]:
    """(есть уличная жалоба, есть внутренняя) по тексту минусов отзыва."""
    sents = [s for s in re.split(r"[.!?\n]", text) if COMPLAINT.search(s) and not NEGATED.search(s)]
    return any(STREET.search(s) for s in sents), any(INNER.search(s) and not STREET.search(s) for s in sents)


@dataclass(frozen=True)
class HotelReviews:
    ln_db: float  # самый громкий фасад карты у отеля ночью
    reviews: int
    street: int
    inner: int


@dataclass(frozen=True)
class Contrast:
    kind: str  # street | inner
    loud_rate: float
    quiet_rate: float
    ratio: float
    ci_low: float
    ci_high: float
    p_value: float
    complaints: int


def _rates(hotels: list[HotelReviews], kind: str) -> tuple[float, float, float]:
    def rate(sel: list[HotelReviews]) -> float:
        complaints: int = sum(getattr(h, kind) for h in sel)
        return complaints / max(1, sum(h.reviews for h in sel))

    loud = rate([h for h in hotels if h.ln_db >= LOUD_LN_DB])
    quiet = rate([h for h in hotels if h.ln_db < LOUD_LN_DB])
    return loud, quiet, loud / quiet if quiet else float("nan")


def contrast(hotels: list[HotelReviews], kind: str) -> Contrast:
    rnd = random.Random(SEED)
    loud, quiet, ratio = _rates(hotels, kind)
    boots = sorted(_rates(rnd.choices(hotels, k=len(hotels)), kind)[2] for _ in range(RESAMPLES))
    lns, beats = [h.ln_db for h in hotels], 0
    for _ in range(RESAMPLES):
        rnd.shuffle(lns)
        shuffled = [HotelReviews(ln, h.reviews, h.street, h.inner) for h, ln in zip(hotels, lns, strict=True)]
        beats += _rates(shuffled, kind)[2] >= ratio
    lo, hi = boots[int(0.025 * RESAMPLES)], boots[int(0.975 * RESAMPLES)]
    total = sum(getattr(h, kind) for h in hotels)
    return Contrast(kind, loud, quiet, ratio, lo, hi, (beats + 1) / (RESAMPLES + 1), total)


def bands(hotels: list[HotelReviews], edges: tuple[float, ...] = (55, 60, 65)) -> list[dict[str, Any]]:
    """Доля уличных жалоб по полосам Ln карты: монотонность видна глазами, без модели."""
    out, lo = [], 0.0
    for hi in (*edges, 200.0):
        sel = [h for h in hotels if lo <= h.ln_db < hi]
        n, street = sum(h.reviews for h in sel), sum(h.street for h in sel)
        label = f"{lo:.0f}–{hi:.0f}" if hi < 200 else f"≥{lo:.0f}"
        out.append(
            {"band": label, "hotels": len(sel), "reviews": n, "street": street, "rate": street / n if n else 0.0}
        )
        lo = hi
    return out
