"""migrasi pertama tabel matkul

Revision ID: 3e19dfc432ef
Revises: 
Create Date: 2026-12-08 21:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "3e19dfc432ef"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "matkul",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("kode", sa.String(length=12), nullable=False),
        sa.Column("nama", sa.Text(), nullable=False),
        sa.Column("sks", sa.Integer(), nullable=False),
        sa.CheckConstraint("sks BETWEEN 1 AND 6", name="matkul_sks_check"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("kode"),
    )


def downgrade() -> None:
    op.drop_table("matkul")
