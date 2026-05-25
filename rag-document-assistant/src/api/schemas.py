"""Pydantic models for the API."""
from typing import List

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    k: int = Field(4, ge=1, le=20)


class SourceDoc(BaseModel):
    file: str
    page: int
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc]


class StatusResponse(BaseModel):
    status: str
    vector_count: int
