"""Search smoke: validate partial counts and hard filters, require a positive data control."""

import json
import os
import re
import sys
from collections.abc import Callable
from typing import Any
from urllib.request import Request, urlopen
from uuid import UUID

QUERIES = (
    "тихий номер с видом на закат недалеко от моря",
    "с собакой до 10 кг, рядом парк",
    "чтобы ночью работала аптека и был быстрый интернет",
    "рядом зарядка для электромобиля",
    "с видом на море, чтобы дойти до пляжа за 10 минут",
)
LIMIT = 5
CONTROL_QUERY = "Барселона"
Json = dict[str, Any]


def request_search(api: str, query: str, limit: int) -> Json:
    payload = {"query": query, "limit": limit, "create_missing_features": False}
    request = Request(
        api.rstrip("/") + "/api/v1/search",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)  # type: ignore[no-any-return]


def condition_summary(parsed: Json, result: Json) -> list[tuple[str, bool]]:
    matches, conditions = result["matches"], [*parsed["must"], *parsed["nice"]]
    if not isinstance(matches, list) or len(matches) != len(conditions):
        raise ValueError("matches не соответствует разобранным условиям")
    groups, hard, seen = {}, {}, set()
    for index, condition in enumerate(conditions):
        match = matches[index]
        if match["feature_code"] != condition["feature_code"] or match["status"] not in {
            "match",
            "mismatch",
            "unknown",
            "conflict",
        }:
            raise ValueError("неверный признак или статус в matches")
        required = index < len(parsed["must"])
        if match.get("required") is not required:
            raise ValueError("must/nice перепутаны в matches")
        identity = tuple(str(condition.get(k)) for k in ("feature_code", "op", "detail", "value", "values"))
        if identity in seen:
            continue
        seen.add(identity)
        status = "unknown" if match.get("details", {}).get("knowledge_status") == "stale" else match["status"]
        if status == "match" and not match.get("observation_ids"):
            raise ValueError("совпадение без observation_ids")
        key = (condition.get("group") or condition["feature_code"], required)
        groups.setdefault(key, {}).setdefault(condition["feature_code"], []).append(status)
        hard[key] = hard.get(key, False) or condition.get("hard", False)
    return [(_group_status(list(branches.values())), hard[key]) for key, branches in groups.items()]


def _group_status(branches: list[list[str]]) -> str:
    if any(all(s == "match" for s in b) for b in branches):
        return "match"
    if all(any(s == "mismatch" for s in b) for b in branches):
        return "mismatch"
    return "unknown"


def inspect_response(body: Json, limit: int) -> tuple[int, int, list[str]]:
    UUID(body["query_id"])
    parsed = body["parsed"]
    if not all(isinstance(parsed[key], list) for key in ("must", "nice", "unmapped")):
        raise ValueError("некорректный parsed")
    ids: set[str] = set()
    for key in ("results", "needs_verification"):
        rows = body[key]
        if not isinstance(rows, list) or len(rows) > min(limit, 15):
            raise ValueError(f"неверный список или превышен лимит {key}")
        for row in rows:
            hotel_id = row["hotel"]["id"]
            if hotel_id in ids:
                raise ValueError("отель повторяется в выдаче или смешаны группы")
            ids.add(hotel_id)
            groups = condition_summary(parsed, row)
            count = sum(status == "match" for status, _ in groups)
            total = len(groups) + len(set(parsed["unmapped"]))
            if row.get("matched_count", count) != count or row.get("total_conditions", total) != total:
                raise ValueError("счётчик совпадений не соответствует условиям")
            confirmed = (count > 0 or total == 0) and all(not hard or status == "match" for status, hard in groups)
            confirmed = confirmed and not any(
                re.search(r"\b(?:строго|только|обязательно)\b", u) for u in parsed["unmapped"]
            )
            violated = any(hard and status == "mismatch" for status, hard in groups)
            pending = bool(parsed["unmapped"]) or any(status in {"unknown", "conflict"} for status, _ in groups)
            if key == "results" and not confirmed:
                raise ValueError("нет совпадений или не выполнен hard-фильтр в results")
            if key == "needs_verification" and (confirmed or violated or not pending):
                raise ValueError("неверная классификация needs_verification")
    return len(body["results"]), len(body["needs_verification"]), parsed["unmapped"]


def run(api: str, fetch: Callable[[str, str, int], Json] = request_search) -> int:
    failed = False
    for query in (*QUERIES, CONTROL_QUERY):
        control = query == CONTROL_QUERY
        try:
            body = fetch(api, query, 1 if control else LIMIT)
            shown, unknown, unmapped = inspect_response(body, 1 if control else LIMIT)
            if control and (shown == 0 or body["parsed"]["must"] or unmapped):
                raise ValueError("контрольный поиск без условий не нашёл отели; проверьте загрузку демоданных")
            details = f"; не распознано: {', '.join(unmapped)}" if unmapped else ""
            label = "контроль" if control else "поиск"
            print(f"  {label} {query}: в основной выдаче {shown}, требуют проверки {unknown}{details}")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            print(f"ОШИБКА: поиск {query}: {exc}", file=sys.stderr)
            failed = True
    if failed:
        print("ОШИБКА: смоук-поиск не прошёл (docker compose logs api)", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(run(os.environ.get("API", "http://localhost:8000")))
