"""add chunk fields

Revision ID: 91e5b833891f
Revises: 0736612f78e5
Create Date: 2025-11-13 11:37:04.027777

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '91e5b833891f'
down_revision: Union[str, Sequence[str], None] = '0736612f78e5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TABLE filings ADD COLUMN chunk_index INTEGER DEFAULT 0")
    op.execute("ALTER TABLE filings ADD COLUMN chunk_total INTEGER DEFAULT 1")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE filings DROP COLUMN IF EXISTS chunk_index")
    op.execute("ALTER TABLE filings DROP COLUMN IF EXISTS chunk_total")
