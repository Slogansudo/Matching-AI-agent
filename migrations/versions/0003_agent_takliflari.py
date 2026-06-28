"""agent_takliflari jadvalini yaratish

Revision ID: 0003_agent_takliflari
Revises: 0002_malumotlar
Create Date: 2026-06-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_agent_takliflari"
down_revision: Union[str, None] = "0002_malumotlar"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_takliflari",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "zapros_id",
            sa.Integer(),
            sa.ForeignKey("zaproslar.id"),
            nullable=False,
        ),
        sa.Column(
            "mashina_id",
            sa.Integer(),
            sa.ForeignKey("malumotlar.id"),
            nullable=False,
        ),
        sa.Column("zapros_yaratilgan_vaqti", sa.DateTime(), nullable=False),
        sa.Column("agent_taklif_bergan_vaqti", sa.DateTime(), nullable=False),
        sa.Column("masofa_km", sa.Float(), nullable=True),
        sa.Column("distance_score", sa.Float(), nullable=True),
        sa.Column("same_region", sa.Integer(), nullable=True),
        sa.Column("ml_score", sa.Float(), nullable=True),
        sa.Column("final_score", sa.Float(), nullable=True),
        sa.Column("reyting_orni", sa.Integer(), nullable=True),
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
    op.create_index(
        "ix_agent_takliflari_zapros_id", "agent_takliflari", ["zapros_id"]
    )
    op.create_index(
        "ix_agent_takliflari_mashina_id", "agent_takliflari", ["mashina_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_agent_takliflari_mashina_id", table_name="agent_takliflari")
    op.drop_index("ix_agent_takliflari_zapros_id", table_name="agent_takliflari")
    op.drop_table("agent_takliflari")
