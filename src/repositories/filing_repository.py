from sqlalchemy import text
from sqlalchemy.orm import Session

from src.models import Filing


class FilingRepository:
    def __init__(self, session: Session):
        self.session = session

    def count(self) -> int:
        return self.session.query(Filing).count()

    def search_similar(
        self, query_embedding: list[float], limit: int = 10
    ) -> list[tuple[Filing, float]]:
        result = self.session.execute(
            text("""
                SELECT *,
                       1 - (embedding <=> CAST(:query_embedding AS vector)) as similarity
                FROM filings
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> CAST(:query_embedding AS vector)
                LIMIT :limit
            """),
            {"query_embedding": str(query_embedding), "limit": limit},
        )

        results = []
        for row in result:
            filing = Filing(
                id=row.id,
                ticker=row.ticker,
                accession_number=row.accession_number,
                filing_type=row.filing_type,
                text=row.text,
                embedding=row.embedding,
                char_count=row.char_count,
                chunk_index=row.chunk_index,
                chunk_total=row.chunk_total,
                created_at=row.created_at,
            )
            results.append((filing, float(row.similarity)))

        return results
