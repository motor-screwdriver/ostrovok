"""Open Data BCN (CKAN /data/api/3/action/): поиск ресурса пакета и скачивание в кэш."""

import re
from pathlib import Path
from typing import Any

from odin_data.infrastructure.http import SourceUnavailable, download, get_json

CKAN = "https://opendata-ajuntament.barcelona.cat/data/api/3/action"


def package(package_id: str, cache: Path) -> dict[str, Any]:
    data = get_json(f"{CKAN}/package_show", cache / "bcn" / f"pkg_{package_id}.json", params={"id": package_id})
    if not data.get("success"):
        raise SourceUnavailable(f"CKAN package {package_id}: {data.get('error')}")
    result: dict[str, Any] = data["result"]
    return result


def resource(package_id: str, name_pattern: str, cache: Path, suffix: str) -> tuple[Path, dict[str, Any]]:
    """Скачивает первый ресурс пакета, чьё имя подходит под regex. Возвращает (путь, метаданные пакета)."""
    pkg = package(package_id, cache)
    for res in pkg["resources"]:
        if re.search(name_pattern, res.get("name") or "", re.IGNORECASE):
            dest = cache / "bcn" / f"{package_id}__{res['id'][:8]}{suffix}"
            return download(res["url"], dest), pkg
    raise SourceUnavailable(f"CKAN {package_id}: нет ресурса /{name_pattern}/")


def version_of(pkg: dict[str, Any]) -> str:
    return str(pkg.get("metadata_modified", ""))[:10] or "unknown"
