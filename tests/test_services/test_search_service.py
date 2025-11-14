import pytest
from src.services.search_service import SearchService
from src.models import Filing


def test_search_returns_results(db_session, sample_filings, embedding_model):
    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search
    service = SearchService(db_session, embedding_model)
    results = service.search("artificial intelligence", top_k=2)

    assert len(results) == 2
    assert "ticker" in results[0]
    assert "similarity" in results[0]
    assert "snippet" in results[0]
    assert "char_count" in results[0]


def test_search_returns_most_similar_first(db_session, sample_filings, embedding_model):
    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search for AI - should return GOOGL first
    service = SearchService(db_session, embedding_model)
    results = service.search("artificial intelligence", top_k=3)

    assert results[0]["ticker"] == "GOOGL"


def test_search_respects_top_k(db_session, sample_filings, embedding_model):
    # Insert test data
    for filing in sample_filings:
        embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
        f = Filing(**filing, embedding=embedding)
        db_session.add(f)
    db_session.commit()

    # Search with top_k=1
    service = SearchService(db_session, embedding_model)
    results = service.search("software", top_k=1)

    assert len(results) == 1


def test_search_snippet_is_truncated(db_session, sample_filings, embedding_model):
    # Insert test data with long text
    long_text = "A" * 500
    filing = {
        "ticker": "TEST",
        "text": long_text,
        "char_count": 500,
    }
    embedding = list(embedding_model.embed([filing["text"]]))[0].tolist()
    f = Filing(**filing, embedding=embedding)
    db_session.add(f)
    db_session.commit()

    # Search
    service = SearchService(db_session, embedding_model)
    results = service.search("test", top_k=1)

    assert len(results[0]["snippet"]) == 200


def test_search_with_empty_database(db_session, embedding_model):
    # Search empty database
    service = SearchService(db_session, embedding_model)
    results = service.search("test", top_k=10)

    assert len(results) == 0
