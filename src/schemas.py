from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query text")
    top_k: int = Field(10, ge=1, le=50, description="Number of results to return")


class SearchResult(BaseModel):
    ticker: str
    similarity: float
    snippet: str
    char_count: int | None
    chunk_index: int
    chunk_total: int


class SearchResponse(BaseModel):
    results: list[SearchResult]
    query: str
    total_results: int
