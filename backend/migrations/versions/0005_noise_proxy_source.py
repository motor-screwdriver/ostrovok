"""Оценка шума по OSM — свой источник osm_noise_proxy: старые наблюдения quiet_side переименовать и пересвернуть.

noise.noise_proxy писал source=osm с уверенностью 0.75 × 0.9 = 0.675 и спорил с официальной картой шума на 42%
фасадов (r=0.31 по 837 фасадам). Теперь у оценки свой источник с доверием 0.5 (catalog/trust.yaml): 0.45 — ниже
порога конфликта. Свёртка берёт последнее наблюдение каждого источника, поэтому старые наблюдения под именем osm
навсегда остались бы в споре: переименовываем их, уверенность × 0.5/0.75, и ставим verify по quiet_side.

Revision ID: 0005_noise_proxy_source
Revises: 0004_hotel_ask_log
"""

from alembic import op

revision = "0005_noise_proxy_source"
down_revision = "0004_hotel_ask_log"
branch_labels = None
depends_on = None

MARK = "source_renamed_from"


def upgrade() -> None:
    op.execute(
        f"""UPDATE observations SET source = 'osm_noise_proxy', confidence = confidence * 0.5 / 0.75,
              evidence = evidence || '{{"{MARK}": "osm"}}'::jsonb
            WHERE feature_code = 'quiet_side' AND source = 'osm' AND method = 'geo_compute'"""
    )
    op.execute(
        """INSERT INTO jobs (kind, payload, idempotency_key, priority)
           SELECT 'verify', jsonb_build_object('unit_id', unit_id::text, 'feature_code', feature_code),
                  'verify:' || unit_id || ':' || feature_code || '#migration0005', 100
           FROM feature_values WHERE feature_code = 'quiet_side'
           ON CONFLICT (idempotency_key) DO NOTHING"""
    )


def downgrade() -> None:
    op.execute(
        f"""UPDATE observations SET source = 'osm', confidence = confidence * 0.75 / 0.5, evidence = evidence - '{MARK}'
            WHERE evidence ? '{MARK}'"""
    )
