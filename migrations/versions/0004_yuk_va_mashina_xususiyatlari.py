"""yuk va mashina xususiyatlari qo'shish

Revision ID: 0004_yuk_xususiyat
Revises: 0003_agent_takliflari
Create Date: 2026-06-28
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_yuk_xususiyat"
down_revision: Union[str, None] = "0003_agent_takliflari"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("zaproslar", sa.Column("yuk_vazni_tonna", sa.Float(), nullable=False, server_default="1.0"))
    op.add_column("zaproslar", sa.Column("yuk_hajmi_m3", sa.Float(), nullable=True))
    op.add_column("zaproslar", sa.Column("yuk_turi", sa.String(length=50), nullable=False, server_default="umumiy"))

    op.add_column("malumotlar", sa.Column("sig_im_tonna", sa.Float(), nullable=False, server_default="5.0"))
    op.add_column("malumotlar", sa.Column("hajm_m3", sa.Float(), nullable=True))
    op.add_column("malumotlar", sa.Column("mashina_turi", sa.String(length=50), nullable=False, server_default="yuk_mashinasi"))

    op.add_column("agent_takliflari", sa.Column("capacity_ratio", sa.Float(), nullable=True))
    op.add_column("agent_takliflari", sa.Column("capacity_score", sa.Float(), nullable=True))
    op.add_column("agent_takliflari", sa.Column("tur_mos", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("agent_takliflari", "tur_mos")
    op.drop_column("agent_takliflari", "capacity_score")
    op.drop_column("agent_takliflari", "capacity_ratio")

    op.drop_column("malumotlar", "mashina_turi")
    op.drop_column("malumotlar", "hajm_m3")
    op.drop_column("malumotlar", "sig_im_tonna")

    op.drop_column("zaproslar", "yuk_turi")
    op.drop_column("zaproslar", "yuk_hajmi_m3")
    op.drop_column("zaproslar", "yuk_vazni_tonna")
