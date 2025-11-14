## Local Semantic Search Project

This is a small containerized semantic search project which demonstrates good engineering practices. It has a FastAPI + Postgres w/pgvector backend. I followed a TDD approach where unit tests were written before repository or service methods. I also added up/down migrations with alembic. Setup is automated with a Makefile with simple targets.

The small service uses BAAI/bge-small-en-v1.5 for embedding the 10k document text and embedding user queries for semantic search. we return the top k most similar documents. 

## setup 
run 'make docker-up'. The first time you run the semantic-search container it will run the migrations and seed the database with the embeddings from the sample 10k test data. This might take a few minutes depending on your CPU. The API will be available at HTTP port 8000. 

## testing
Ensure that your postgres container is running & seeded before you run 'make test'. 

## API Usage

Health check:
```bash
curl http://localhost:8000/health
```

Search:
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the main revenue streams?", "top_k": 5}'
``` 