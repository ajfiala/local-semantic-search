from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastembed import TextEmbedding

from src.config import settings
from src.database import get_db
from src.schemas import SearchRequest, SearchResponse, SearchResult
from src.services.search_service import SearchService

embedding_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global embedding_model
    embedding_model = TextEmbedding(model_name=settings.EMBEDDING_MODEL)
    yield


app = FastAPI(
    title="SEC Filings Semantic Search",
    description="Semantic search over SEC 10-K filings using BGE-small embeddings",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "healthy", "model": settings.EMBEDDING_MODEL}


@app.post("/search", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    db: Session = Depends(get_db),
):
    if embedding_model is None:
        raise HTTPException(status_code=503, detail="Embedding model not loaded")

    service = SearchService(db, embedding_model)
    results = service.search(request.query, top_k=request.top_k)

    return SearchResponse(
        results=[SearchResult(**r) for r in results],
        query=request.query,
        total_results=len(results),
    )
