"""Этап dump: pg_dump живой БД -> data/demo/odin.dump без чужого контента (HTML сайтов отелей из source_cache)
и без истории очереди задач (JOBS_CLEANUP).

Фильтровать часть таблицы pg_dump не умеет (--exclude-table-data — только целиком), поэтому: дамп живой БД ->
восстановление во временную БД -> очистка -> дамп временной БД. Живую БД этап не меняет.
"""

import subprocess
from typing import Any

import structlog

from odin_data.bootstrap import Settings

log = structlog.get_logger()
TMP_DB = "odin_dump_tmp"
FOREIGN_CACHE = ("hotel_site",)  # копии чужих сайтов: в репозиторий/дамп не попадают
# История очереди, которую нечем подтвердить и незачем везти в демо: выполненные verify/composite/fan_out/refresh,
# повторные collect (refresh/recollect) и мёртвые задачи. Базовые collect остаются — по их ключам seed идемпотентен;
# задачи отельера (ask/answer) — тоже. За ночь очередь выросла до 213 тыс. строк, после чистки ~61 тыс.
JOBS_CLEANUP = (
    "DELETE FROM jobs WHERE status = 'dead' OR (status = 'done' AND (kind IN ('verify', 'composite', 'fan_out', "
    "'refresh') OR (kind = 'collect' AND payload ? 'refresh')))"
)


def _exec(s: Settings, *args: str, stdin: Any = None, stdout: Any = None) -> subprocess.Popen[bytes]:
    flag = ["-i"] if stdin is not None else []
    return subprocess.Popen(["docker", "exec", *flag, s.db_container, *args], stdin=stdin, stdout=stdout)


def _run(s: Settings, *args: str) -> None:
    subprocess.run(["docker", "exec", s.db_container, *args], check=True)


def clean_copy(s: Settings) -> None:
    """Временная БД = копия живой без FOREIGN_CACHE, истории очереди (JOBS_CLEANUP) и аудитов."""
    _run(s, "dropdb", "-U", "odin", "--if-exists", "--force", TMP_DB)
    _run(s, "createdb", "-U", "odin", TMP_DB)
    src = _exec(s, "pg_dump", "-U", "odin", "-Fc", "odin", stdout=subprocess.PIPE)
    dst = _exec(s, "pg_restore", "-U", "odin", "-d", TMP_DB, "--no-owner", "--no-privileges", stdin=src.stdout)
    if src.stdout:
        src.stdout.close()
    dst.wait()
    if src.wait() != 0:
        raise SystemExit("dump: pg_dump живой БД завершился с ошибкой")
    if dst.returncode not in (0, 1):  # pg_restore отдаёт 1 на безобидных предупреждениях
        raise SystemExit(f"dump: pg_restore завершился с кодом {dst.returncode}")
    sources = ",".join(f"'{x}'" for x in FOREIGN_CACHE)
    # TRUNCATE аудитов: IP и тексты запросов пользователей не уходят в репозиторий
    _run(s, "psql", "-U", "odin", "-d", TMP_DB, "-v", "ON_ERROR_STOP=1", "-c",
         f"DELETE FROM source_cache WHERE source IN ({sources})",
         "-c", JOBS_CLEANUP, "-c", "VACUUM FULL jobs",
         "-c", "TRUNCATE llm_audit, request_audit, client_geo")  # fmt: skip


def dump(s: Settings) -> None:
    out = s.demo_dir / "odin.dump"
    part = out.with_suffix(".dump.part")
    clean_copy(s)
    try:
        with part.open("wb") as fh:
            subprocess.run(["docker", "exec", s.db_container, "pg_dump", "-U", "odin", "-Fc", TMP_DB],
                           stdout=fh, check=True)  # fmt: skip
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)
        _run(s, "dropdb", "-U", "odin", "--if-exists", "--force", TMP_DB)
    log.info("dump_done", mb=round(out.stat().st_size / 1e6, 1), excluded=list(FOREIGN_CACHE))
