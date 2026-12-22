"""add story bullet points

Revision ID: 3ddde3e73974
Revises: c3f8a2e91b40
Create Date: 2026-12-21 21:52:42.795301

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "3ddde3e73974"
down_revision: str | Sequence[str] | None = "c3f8a2e91b40"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "stories",
        sa.Column(
            "bullet_points",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("stories", "bullet_points")
