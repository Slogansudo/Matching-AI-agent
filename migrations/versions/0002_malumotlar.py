"""malumotlar jadvalini yaratish

Revision ID: 0002_malumotlar
Revises: 0001_zaproslar
Create Date: 2026-06-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_malumotlar"
down_revision: Union[str, None] = "0001_zaproslar"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "malumotlar",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("mashina_raqami", sa.String(length=20), nullable=False),
        sa.Column("joriy_lokatsiya", sa.String(length=255), nullable=False),
        sa.Column("lat", sa.Float(), nullable=False),
        sa.Column("lng", sa.Float(), nullable=False),
        sa.Column(
            "holati",
            sa.String(length=50),
            nullable=False,
            server_default="bo_sh",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_unique_constraint(
        "uq_malumotlar_mashina_raqami", "malumotlar", ["mashina_raqami"]
    )
    # lat/lng bo'yicha indeks - eng yaqin mashinalarni qidirishda
    # bounding-box filtrlash tezroq bo'lishi uchun
    op.create_index("ix_malumotlar_lat", "malumotlar", ["lat"])
    op.create_index("ix_malumotlar_lng", "malumotlar", ["lng"])


def downgrade() -> None:
    op.drop_index("ix_malumotlar_lng", table_name="malumotlar")
    op.drop_index("ix_malumotlar_lat", table_name="malumotlar")
    op.drop_constraint("uq_malumotlar_mashina_raqami", "malumotlar", type_="unique")
    op.drop_table("malumotlar")
