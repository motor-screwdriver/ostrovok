"""Скачивание с кэшем в data_pipeline/.cache: повторный запуск не ходит в сеть."""

import hashlib
import json
from pathlib import Path
from typing import Any

import httpx
import structlog

log = structlog.get_logger()
UA = {
    "User-Agent": "OdinStepHackathonBot/0.1 (educational hackathon prototype; https://github.com/ostrovok-hackathon-2026/sys-i-sos)"
}


class SourceUnavailable(RuntimeError):
    """Источник не ответил или поменял формат — этап пропускается с понятной ошибкой."""


def md5_of(path: Path) -> str:
    h = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def expected_md5(url: str) -> str:
    """Сумма из файла «<hash>  <имя>» (формат Geofabrik .md5)."""
    try:
        resp = httpx.get(url, headers=UA, follow_redirects=True, timeout=60)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise SourceUnavailable(f"{url}: {exc}") from exc
    return resp.text.split()[0].lower()


def download(url: str, dest: Path, *, verify: bool = True, timeout: float = 600, md5_url: str | None = None) -> Path:
    """md5_url: источник отдаёт контрольную сумму — файл сверяется после загрузки, сумма хранится рядом (.md5)."""
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    want = expected_md5(md5_url) if md5_url else None  # до загрузки: «latest» у Geofabrik обновляется раз в сутки
    part = dest.with_suffix(dest.suffix + ".part")
    log.info("download", url=url, dest=str(dest))
    try:
        with (
            httpx.stream("GET", url, headers=UA, follow_redirects=True, timeout=timeout, verify=verify) as resp,
            part.open("wb") as fh,
        ):
            resp.raise_for_status()
            for chunk in resp.iter_bytes(1 << 20):
                fh.write(chunk)
    except httpx.HTTPError as exc:
        part.unlink(missing_ok=True)
        raise SourceUnavailable(f"{url}: {exc}") from exc
    if want and (got := md5_of(part)) != want:
        part.unlink(missing_ok=True)
        raise SourceUnavailable(f"{url}: контрольная сумма {got} != {want}")
    part.rename(dest)
    if want:
        dest.with_name(dest.name + ".md5").write_text(f"{want}  {dest.name}\n", encoding="utf-8")
    return dest


def get_json(url: str, dest: Path, *, params: dict[str, Any] | None = None, verify: bool = True) -> Any:
    """GET JSON с кэшем на диске (ключ — имя файла dest)."""
    if dest.exists():
        return json.loads(dest.read_text(encoding="utf-8"))
    try:
        resp = httpx.get(url, params=params, headers=UA, follow_redirects=True, timeout=120, verify=verify)
        resp.raise_for_status()
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise SourceUnavailable(f"{url}: {exc}") from exc
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data
