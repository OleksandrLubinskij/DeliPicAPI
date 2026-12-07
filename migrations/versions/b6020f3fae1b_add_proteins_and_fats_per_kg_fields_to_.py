"""Add proteins and fats per kg fields to PhysicalActivity model

Revision ID: b6020f3fae1b
Revises: ce50f9c235fc
Create Date: 2026-12-07 15:03:48.735727

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy
from app.database.seed_data import physical_activity_items

# revision identifiers, used by Alembic.
revision: str = 'b6020f3fae1b'
down_revision: Union[str, Sequence[str], None] = 'ce50f9c235fc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("physical_activity_info", sa.Column("protein_per_kg", sa.Float(), nullable=True))
    op.add_column("physical_activity_info", sa.Column("fat_per_kg", sa.Float(), nullable=True))

    conn = op.get_bind()
    for item in physical_activity_items:
        conn.execute(
            sa.text(
                """
                UPDATE physical_activity_info
                SET protein_per_kg = :protein, fat_per_kg = :fat
                WHERE activity_ratio = :ratio
                """
            ),
            {
                "protein": item["protein_per_kg"],
                "fat": item["fat_per_kg"],
                "ratio": item["activity_ratio"],
            },
        )

    op.alter_column("physical_activity_info", "protein_per_kg", nullable=False)
    op.alter_column("physical_activity_info", "fat_per_kg", nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("physical_activity_info", "fat_per_kg")
    op.drop_column("physical_activity_info", "protein_per_kg")
