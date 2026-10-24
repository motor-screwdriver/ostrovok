"""уникальность номера в отеле: (hotel_id, label) для units уровня room

Revision ID: 0002_room_unique
Revises: 0001
Create Date: 2026-10-24 14:00:00
"""
from alembic import op

revision = '0002_room_unique'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # на случай дублей от прежней гонки: оставляем самую раннюю запись (значения признаков удалятся каскадом)
    op.execute(
        "DELETE FROM units a USING units b WHERE a.level = 'room' AND b.level = 'room' "
        "AND a.hotel_id = b.hotel_id AND a.label = b.label AND a.ctid > b.ctid"
    )
    op.create_index(
        'uq_units_room_label', 'units', ['hotel_id', 'label'], unique=True, postgresql_where="level = 'room'"
    )


def downgrade() -> None:
    op.drop_index('uq_units_room_label', table_name='units')
