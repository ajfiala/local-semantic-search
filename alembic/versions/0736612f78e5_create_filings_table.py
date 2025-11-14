"""create filings table

Revision ID: 0736612f78e5
Revises: 
Create Date: 2025-11-13 11:14:38.136040

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0736612f78e5'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Install pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Create filings table
    op.execute("""
        CREATE TABLE filings (
            id SERIAL PRIMARY KEY,
            ticker VARCHAR(10) NOT NULL,
            accession_number VARCHAR(50),
            filing_type VARCHAR(10),
            text TEXT NOT NULL,
            embedding vector(384),
            char_count INTEGER,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)

    # Create indexes
    op.execute("CREATE INDEX idx_filings_ticker ON filings(ticker)")
    op.execute("""
        CREATE INDEX idx_filings_embedding ON filings
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TABLE IF EXISTS filings CASCADE")
    op.execute("DROP EXTENSION IF EXISTS vector CASCADE")
