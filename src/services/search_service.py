from fastembed import TextEmbedding
from sqlalchemy.orm import Session

from src.config import settings
from src.repositories.filing_repository import FilingRepository


class SearchService:
    def __init__(self, session: Session, model: TextEmbedding = None):
        self.session = session
        self.repository = FilingRepository(session)
        self.model = model or TextEmbedding(model_name=settings.EMBEDDING_MODEL)

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        # Generate query embedding
        query_embedding = list(self.model.embed([query]))[0].tolist()

        # Search similar filings
        results = self.repository.search_similar(query_embedding, limit=top_k)

        # Format results
        return [
            {
                "ticker": filing.ticker,
                "similarity": similarity,
                "snippet": filing.text[:200],
                "char_count": filing.char_count,
                "chunk_index": filing.chunk_index,
                "chunk_total": filing.chunk_total,
            }
            for filing, similarity in results
        ]
