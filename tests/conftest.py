import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastembed import TextEmbedding

from src.config import settings
from src.models import Base


@pytest.fixture(scope="session")
def embedding_model():
    return TextEmbedding(model_name=settings.EMBEDDING_MODEL)


@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(settings.test_database_url, echo=False)

    # Create pgvector extension and tables
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(test_engine):
    SessionLocal = sessionmaker(bind=test_engine)
    session = SessionLocal()

    # Clean up filings table before each test
    session.execute(text("TRUNCATE TABLE filings RESTART IDENTITY CASCADE"))
    session.commit()

    yield session

    session.close()


@pytest.fixture
def sample_filing():
    return {
        "ticker": "AAPL",
        "accession_number": "0000320193-24-000123",
        "filing_type": "10-K",
        "text": "Apple Inc. designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide.",
        "char_count": 125,
    }


@pytest.fixture
def sample_filings():
    return [
        {
            "ticker": "AAPL",
            "accession_number": "0000320193-24-000123",
            "filing_type": "10-K",
            "text": "Apple Inc. designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide.",
            "char_count": 125,
        },
        {
            "ticker": "MSFT",
            "accession_number": "0001564590-24-000456",
            "filing_type": "10-K",
            "text": "Microsoft Corporation develops, licenses, and supports software products, services, and devices worldwide.",
            "char_count": 106,
        },
        {
            "ticker": "GOOGL",
            "accession_number": "0001652044-24-000789",
            "filing_type": "10-K",
            "text": "Alphabet Inc. offers various products and services including advertising, cloud computing, and artificial intelligence.",
            "char_count": 118,
        },
    ]
