"""Remove five misidentified Openverse photographs from the demo's La Pau gallery.

Pau matched the street Pau Claris and Sant Pau, not Hotel Boutique La Pau.
The verified nearby Commons photographs remain available as the existing fallback.
"""

from alembic import op

revision = "0009_lapau_media"
down_revision = "0008_audit_details"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        DELETE FROM hotel_media m USING hotels h
        WHERE m.hotel_id = h.id AND h.name = 'Hotel Boutique La Pau'
          AND m.source = 'openverse'
          AND (m.title ILIKE '%Claris%' OR m.title ILIKE '%Saint Pau%'
               OR m.title ILIKE '%Sant Pau%')
    """)


def downgrade() -> None:
    # Data correction: deliberately do not restore known photographs of other places.
    pass
