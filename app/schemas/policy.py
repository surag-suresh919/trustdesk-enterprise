
from pydantic import BaseModel, Field


class PolicySearchRequest(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=4000
    )

    top_k: int = Field(
        default=4,
        ge=1,
        le=10
    )


class PolicySearchResult(BaseModel):

    chunk_id: int
    document_id: str
    title: str
    content: str
    chunk_index: int
    similarity: float
