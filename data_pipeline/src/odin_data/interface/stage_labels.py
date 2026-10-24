"""Этап разметки: data/labels/labels.csv."""

import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import db, labels_db, labels_independent
from odin_data.infrastructure.http import SourceUnavailable

log = structlog.get_logger()


def labels(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        rows = labels_db.build_rows(conn)
        try:
            independent = labels_independent.load(conn, s.cache_dir)
        except SourceUnavailable as exc:  # без сети независимых меток просто нет — eval об этом скажет
            log.warning("independent_labels_unavailable", error=str(exc))
            independent = []
    n = labels_db.write_csv(rows, s.labels_dir / "labels.csv")
    m = labels_db.write_csv(independent, s.labels_dir / "labels_independent.csv")
    log.info("labels_written", rows=n, independent=m)
