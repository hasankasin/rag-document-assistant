"""FastAPI backend for the RAG assistant."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.api.schemas import QueryRequest, QueryResponse, StatusResponse
from src.retrieval.qa_chain import answer
from src.retrieval.retriever import collection_count

app = FastAPI(
    title="RAG Document Assistant",
    description="Ask questions about your documents with citations",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=StatusResponse)
def root():
    try:
        count = collection_count()
    except Exception:
        count = 0
    return StatusResponse(status="ok", vector_count=count)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    try:
        result = answer(request.question, k=request.k)
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(500, f"Query failed: {e}")
