"""Индекс объединения активных запросов сбора. Данные не меняет.

Revision ID: 0003_active_collect
Revises: 0002_room_unique
"""

from alembic import op

revision = "0003_active_collect"
down_revision = "0002_room_unique"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_jobs_active_collect "
            "ON jobs ((payload->>'unit_id'), (payload->>'feature_code')) "
            "WHERE kind = 'collect' AND status IN ('queued', 'running')"
        )


def downgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS ix_jobs_active_collect")
