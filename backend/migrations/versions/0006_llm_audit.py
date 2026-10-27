"""Аудит вызовов LLM: кто (IP, User-Agent, маршрут), что (purpose, текст запроса) и сколько (токены, ₽, задержка).

Revision ID: 0006_llm_audit
Revises: 0005_noise_proxy_source
"""

import sqlalchemy as sa
from alembic import op

revision = "0006_llm_audit"
down_revision = "0005_noise_proxy_source"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "llm_audit",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("service", sa.Text()),
        sa.Column("client_ip", sa.Text()),
        sa.Column("user_agent", sa.Text()),
        sa.Column("route", sa.Text()),
        sa.Column("request_id", sa.Text()),
        sa.Column("purpose", sa.Text(), nullable=False),
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("error", sa.Text()),
        sa.Column("input_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column("output_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column("rub", sa.Float(), server_default="0", nullable=False),
        sa.Column("latency_ms", sa.Float(), nullable=False),
        sa.Column("prompt", sa.Text()),
        sa.Index("ix_llm_audit_created", "created_at"),
    )


def downgrade() -> None:
    op.drop_table("llm_audit")
