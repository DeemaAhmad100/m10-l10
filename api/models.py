from typing import List, Dict, Any, Literal

from pydantic import BaseModel, Field


# -------------------- /extract --------------------

class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int


class ExtractResponse(BaseModel):
    entities: List[Entity]


# -------------------- /kg/query --------------------

class KGRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)


class KGResponse(BaseModel):
    cypher: str
    rows: List[Dict[str, Any]]
    count: int


class UnsupportedQueryDetail(BaseModel):
    reason: Literal["unsupported_question"]
    supported_patterns: List[str]


# -------------------- /rag/answer --------------------

class RAGRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    k: int = Field(default=4, ge=1, le=10)


class Citation(BaseModel):
    chunk_id: int
    score: float


class RAGResponse(BaseModel):
    answer: str
    citations: List[Citation]
    confidence: float


# -------------------- Health --------------------

class HealthResponse(BaseModel):
    status: str


class ReadyDetail(BaseModel):
    neo4j: str
    weaviate: str