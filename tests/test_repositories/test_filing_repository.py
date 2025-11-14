import pytest
from src.repositories.filing_repository import FilingRepository


def test_count_empty(db_session):
    repo = FilingRepository(db_session)
    assert repo.count() == 0


def test_count_with_data(db_session, sample_filings, embedding_model):
    repo = FilingRepository(db_session)

    # Insert test data manually
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        from src.models import Filing
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    assert repo.count() == 3


def test_search_similar(db_session, sample_filings, embedding_model):
    repo = FilingRepository(db_session)

    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        from src.models import Filing
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search for "artificial intelligence"
    query_embedding = list(embedding_model.embed(["artificial intelligence"]))[0].tolist()
    results = repo.search_similar(query_embedding, limit=2)

    assert len(results) == 2

    # Results should be (Filing, similarity_score) tuples
    first_filing, first_score = results[0]
    assert isinstance(first_score, float)
    assert 0 <= first_score <= 1

    # GOOGL should be most similar (mentions AI)
    assert first_filing.ticker == "GOOGL"


def test_search_similar_with_limit(db_session, sample_filings, embedding_model):
    repo = FilingRepository(db_session)

    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        from src.models import Filing
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search with limit=1
    query_embedding = list(embedding_model.embed(["software"]))[0].tolist()
    results = repo.search_similar(query_embedding, limit=1)

    assert len(results) == 1


def test_search_similar_returns_ordered_by_similarity(db_session, sample_filings, embedding_model):
    repo = FilingRepository(db_session)

    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        from src.models import Filing
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search
    query_embedding = list(embedding_model.embed(["cloud computing"]))[0].tolist()
    results = repo.search_similar(query_embedding, limit=3)

    # Check results are ordered by descending similarity
    similarities = [score for _, score in results]
    assert similarities == sorted(similarities, reverse=True)
