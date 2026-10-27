"""«Какой номер просить»: сторона здания и этаж из значений фасадов → просьба на ресепшен (EN/ES/RU).

Без LLM: фразы собираются из шаблонов, факты — только известные значения фасадов (или подтверждённые отельером).
Этаж — европейский счёт, как в данных: 0 — первый (planta baja), «5-й и выше» — пятый над ним.
"""

from dataclasses import dataclass
from typing import Any

from odin_api.domain.room_phrases import Wish, texts

SIMPLE = {"sea_view": "sea", "sunset_view": "sunset", "sunrise_over_sea": "sunrise", "quiet_side": "quiet"}
LANDMARKS = {"sagrada_familia_view": "sagrada", "montjuic_view": "montjuic", "tibidabo_view": "tibidabo"}


@dataclass(frozen=True)
class SideFit:
    side: str
    azimuth: float | None
    wishes: tuple[Wish, ...]

    @property
    def min_floor(self) -> int:
        return max((w.from_floor or 0 for w in self.wishes), default=0)


def _kind(code: str, title: str) -> tuple[str, str | None] | None:
    """(вид пожелания, имя ориентира для «вид на …» агентских признаков) или None — признак не про сторону здания."""
    if code in SIMPLE:
        return SIMPLE[code], None
    if code in LANDMARKS:
        return LANDMARKS[code], None
    if code.startswith("view_") and title.lower().startswith("вид на "):
        return "landmark", title[len("вид на ") :]
    return None


def _holds(f: dict[str, Any]) -> bool:
    attested = (f.get("details") or {}).get("verification_status") == "hotelier_attested"
    return f.get("value") is True and (f.get("status") == "known" or attested)


def _wish(f: dict[str, Any]) -> Wish | None:
    kind = _kind(str(f.get("feature_code")), str(f.get("title") or ""))
    if kind is None or not _holds(f):
        return None
    floor = (f.get("details") or {}).get("from_floor")
    return Wish(
        f["feature_code"], str(f.get("title") or ""), kind[0], kind[1], floor if isinstance(floor, int) else None
    )


def side_fits(units: list[dict[str, Any]], features: list[dict[str, Any]], codes: list[str]) -> list[SideFit]:
    """Стороны с выполненными пожеланиями (из codes; пусто — все известные из каталога, без агентских «вид на …»:
    они редкие и тянут этаж вверх), лучшие первыми."""
    facades = {u["id"]: u for u in units if u.get("level") == "facade" and u.get("facade_side")}
    by_side: dict[str, list[Wish]] = {}
    for f in features:
        unit = facades.get(f.get("unit_id"))
        wish = _wish(f) if unit else None
        if unit and wish and (wish.code in codes if codes else not wish.code.startswith("view_")):
            by_side.setdefault(unit["facade_side"], []).append(wish)
    azimuth = {u["facade_side"]: u.get("azimuth_deg") for u in facades.values()}
    fits = [SideFit(side, azimuth.get(side), tuple(ws)) for side, ws in by_side.items()]
    return sorted(fits, key=lambda s: (-len({w.code for w in s.wishes}), s.min_floor, s.side))


def room_request(units: list[dict[str, Any]], features: list[dict[str, Any]], codes: list[str]) -> dict[str, Any]:
    fits = side_fits(units, features, codes)
    if not fits:
        return {"available": False, "side": None, "azimuth_deg": None, "min_floor": None, "wishes": [],
                "missing": codes, "texts": {}}  # fmt: skip
    best = fits[0]
    got = {w.code for w in best.wishes}
    return {
        "available": True,
        "side": best.side,
        "azimuth_deg": best.azimuth,
        "min_floor": best.min_floor or None,
        "wishes": [{"feature_code": w.code, "title": w.title, "from_floor": w.from_floor} for w in best.wishes],
        "missing": [c for c in codes if c not in got],
        "texts": texts(best.side, best.wishes, best.min_floor),
    }
