"""Conservative comparisons: only like-for-like measurements can contradict a claim."""

import math
from typing import Any


def decision(claim: dict[str, Any], sample: dict[str, Any]) -> tuple[str, str]:
    if not sample.get("comparable"):
        return "insufficient_evidence", sample.get("reason", "Условия измерения не совпадают")
    actual, stated = sample.get("value"), claim.get("value")
    if actual is None or stated is None:
        return "insufficient_evidence", "Источник не содержит явного значения"
    if isinstance(stated, bool) and isinstance(actual, bool):
        agrees = stated is actual
    elif type(stated) in (float, int) and type(actual) in (float, int):
        if not all(math.isfinite(v) for v in (stated, actual)):
            return "insufficient_evidence", "Некорректное измерение"
        # Minutes: catalog rounding allowance; metres: 30 m endpoint snapping + 10% route uncertainty.
        tolerance = sample.get("tolerance", 0)
        agrees = abs(actual - stated) <= tolerance
    else:
        return "insufficient_evidence", "Несопоставимые типы значений"
    return (
        ("confirmed", "Независимые данные подтверждают утверждение")
        if agrees
        else ("conflict", "Независимые данные противоречат утверждению при одинаковых условиях")
    )
