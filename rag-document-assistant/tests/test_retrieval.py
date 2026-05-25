"""Tests for retrieval (require ChromaDB but no OpenAI)."""
import pytest

from src.api.schemas import QueryRequest, QueryResponse, SourceDoc


def test_query_request_validation():
    req = QueryRequest(question="What is X?", k=4)
    assert req.k == 4


def test_query_request_rejects_too_short():
    with pytest.raises(Exception):
        QueryRequest(question="a", k=4)


def test_query_request_default_k():
    req = QueryRequest(question="What is X?")
    assert req.k == 4


def test_source_doc_schema():
    doc = SourceDoc(file="x.pdf", page=1, excerpt="content")
    assert doc.file == "x.pdf"
