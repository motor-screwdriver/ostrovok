"""Журнал вопросов чата «агент по отелю», оставшихся без фактов (паспорт отельера).

Revision ID: 0004_hotel_ask_log
Revises: 0003_active_collect
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0004_hotel_ask_log"
down_revision = "0003_active_collect"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "hotel_ask_log",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "hotel_id",
            UUID(as_uuid=True),
            sa.ForeignKey("hotels.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Index("ix_hal_hotel_created", "hotel_id", "created_at"),
    )


def downgrade() -> None:
    op.drop_table("hotel_ask_log")
