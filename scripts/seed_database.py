#!/usr/bin/env python3
import json
import sys
from pathlib import Path

from fastembed import TextEmbedding
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        # Try to break at sentence boundary
        if end < len(text):
            last_period = chunk.rfind('. ')
            if last_period > chunk_size // 2:
                end = start + last_period + 1
                chunk = text[start:end]

        chunks.append(chunk)
        start = end - overlap

    return chunks


def seed_database():
    print("Starting database seeding...")

    # Load filings
    filings_path = Path("sec_filings/sec_filings_narrative.json")
    if not filings_path.exists():
        print(f"Error: {filings_path} not found!")
        sys.exit(1)

    print(f"Loading filings from {filings_path}...")
    with open(filings_path, "r") as f:
        filings = json.load(f)

    print(f"Loaded {len(filings)} filings")

    # Initialize embedding model
    print(f"Loading embedding model: {settings.EMBEDDING_MODEL}...")
    model = TextEmbedding(model_name=settings.EMBEDDING_MODEL)
    print("Model loaded successfully")

    # Connect to database
    engine = create_engine(settings.database_url, echo=False)
    Session = sessionmaker(bind=engine)

    # Check if already seeded
    with Session() as session:
        result = session.execute(text("SELECT COUNT(*) FROM filings")).scalar()
        if result > 0:
            print(f"Database already contains {result} filings. Skipping seed.")
            return

    # Process filings and create chunks
    all_chunks = []
    for filing in filings:
        chunks = chunk_text(filing["text"], chunk_size=1000, overlap=100)
        for idx, chunk in enumerate(chunks):
            all_chunks.append({
                "ticker": filing["ticker"],
                "accession_number": filing.get("accession_number"),
                "filing_type": filing.get("filing_type", "10-K"),
                "text": chunk,
                "char_count": len(chunk),
                "chunk_index": idx,
                "chunk_total": len(chunks),
            })

    print(f"Created {len(all_chunks)} chunks from {len(filings)} filings")
    print(f"Average chunks per filing: {len(all_chunks) / len(filings):.1f}\n")

    # Process chunks in batches
    batch_size = settings.EMBEDDING_BATCH_SIZE
    total_batches = (len(all_chunks) + batch_size - 1) // batch_size

    print(f"Generating embeddings and inserting {len(all_chunks)} chunks...")
    print(f"Batch size: {batch_size}, Total batches: {total_batches}\n")

    with Session() as session:
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i : i + batch_size]
            batch_num = (i // batch_size) + 1

            # Get texts for embedding
            texts = [chunk["text"] for chunk in batch]

            # Generate embeddings
            embeddings = list(model.embed(texts))

            # Prepare rows for bulk insert
            rows = []
            for chunk, embedding in zip(batch, embeddings):
                rows.append({
                    "ticker": chunk["ticker"],
                    "accession_number": chunk.get("accession_number"),
                    "filing_type": chunk.get("filing_type", "10-K"),
                    "text": chunk["text"],
                    "embedding": embedding.tolist(),
                    "char_count": chunk.get("char_count"),
                    "chunk_index": chunk["chunk_index"],
                    "chunk_total": chunk["chunk_total"],
                })

            # Bulk insert
            session.execute(
                text("""
                    INSERT INTO filings (ticker, accession_number, filing_type, text, embedding, char_count, chunk_index, chunk_total)
                    VALUES (:ticker, :accession_number, :filing_type, :text, :embedding, :char_count, :chunk_index, :chunk_total)
                """),
                rows,
            )
            session.commit()

            print(f"[{batch_num}/{total_batches}] Processed {min(i + batch_size, len(all_chunks))}/{len(all_chunks)} chunks")

    print("\n✅ Database seeding completed successfully!")


if __name__ == "__main__":
    seed_database()
