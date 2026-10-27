"""Аудит: ответ LLM рядом с запросом, язык и источник перехода посетителя, геолокация IP (client_geo).

Revision ID: 0008_audit_details
Revises: 0007_request_audit
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0008_audit_details"
down_revision = "0007_request_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("llm_audit", sa.Column("response", sa.Text()))
    op.add_column("request_audit", sa.Column("accept_language", sa.Text()))
    op.add_column("request_audit", sa.Column("referer", sa.Text()))
    op.create_table(
        "client_geo",
        sa.Column("ip", sa.Text(), primary_key=True),
        sa.Column("country", sa.Text()),
        sa.Column("country_code", sa.Text()),
        sa.Column("region", sa.Text()),
        sa.Column("city", sa.Text()),
        sa.Column("lat", sa.Float()),
        sa.Column("lon", sa.Float()),
        sa.Column("timezone", sa.Text()),
        sa.Column("isp", sa.Text()),
        sa.Column("org", sa.Text()),
        sa.Column("asn", sa.Text()),
        sa.Column("mobile", sa.Boolean()),
        sa.Column("proxy", sa.Boolean()),
        sa.Column("hosting", sa.Boolean()),
        sa.Column("raw", JSONB()),
        sa.Column("fetched_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("client_geo")
    op.drop_column("request_audit", "referer")
    op.drop_column("request_audit", "accept_language")
    op.drop_column("llm_audit", "response")
