"""Аудит HTTP-запросов к API: кто (IP, User-Agent), что (метод, путь, параметры, тело), с каким исходом и задержкой.

Revision ID: 0007_request_audit
Revises: 0006_llm_audit
"""

import sqlalchemy as sa
from alembic import op

revision = "0007_request_audit"
down_revision = "0006_llm_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "request_audit",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("client_ip", sa.Text()),
        sa.Column("user_agent", sa.Text()),
        sa.Column("route", sa.Text()),
        sa.Column("request_id", sa.Text()),
        sa.Column("method", sa.Text(), nullable=False),
        sa.Column("path", sa.Text(), nullable=False),
        sa.Column("query", sa.Text()),
        sa.Column("body", sa.Text()),
        sa.Column("status", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Float(), nullable=False),
        sa.Index("ix_request_audit_created", "created_at"),
    )


def downgrade() -> None:
    op.drop_table("request_audit")
