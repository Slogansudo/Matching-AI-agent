"""zaproslar jadvalini yaratish

Revision ID: 0001_zaproslar
Revises:
Create Date: 2026-06-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_zaproslar"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "zaproslar",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("yuk_ortish_joyi", sa.String(length=255), nullable=False),
        sa.Column("yuk_ortish_joyi_lat", sa.Float(), nullable=False),
        sa.Column("yuk_ortish_joyi_lng", sa.Float(), nullable=False),
        sa.Column("yuk_tushirish_joyi", sa.String(length=255), nullable=False),
        sa.Column("yuk_tushirish_joyi_lat", sa.Float(), nullable=True),
        sa.Column("yuk_tushirish_joyi_lng", sa.Float(), nullable=True),
        sa.Column("yuklash_sanasi", sa.DateTime(), nullable=False),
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
    op.create_index("ix_zaproslar_yuklash_sanasi", "zaproslar", ["yuklash_sanasi"])

    # PostgreSQL trigger: yangi zapros qo'shilganda LISTEN/NOTIFY kanaliga
    # xabar yuboradi. AI agent shu kanalga obuna bo'lib, real vaqt rejimida
    # (polling'siz) yangi zaprosni darhol biladi.
    op.execute(
        """
        CREATE OR REPLACE FUNCTION notify_yangi_zapros() RETURNS trigger AS $$
        BEGIN
            PERFORM pg_notify('yangi_zapros', NEW.id::text);
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_yangi_zapros
        AFTER INSERT ON zaproslar
        FOR EACH ROW
        EXECUTE FUNCTION notify_yangi_zapros();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_yangi_zapros ON zaproslar;")
    op.execute("DROP FUNCTION IF EXISTS notify_yangi_zapros;")
    op.drop_index("ix_zaproslar_yuklash_sanasi", table_name="zaproslar")
    op.drop_table("zaproslar")
