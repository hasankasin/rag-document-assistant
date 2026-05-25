"""Tests for the chunker."""
from langchain.docstore.document import Document

from src.ingestion.chunker import chunk_documents


def test_chunker_splits_long_text():
    long_text = " ".join(["This is a sentence."] * 200)
    doc = Document(page_content=long_text, metadata={"source_file": "test.txt"})
    chunks = chunk_documents([doc], chunk_size=200, chunk_overlap=20)
    assert len(chunks) > 1
    assert all(len(c.page_content) <= 220 for c in chunks)


def test_chunker_preserves_metadata():
    doc = Document(
        page_content="Short text.",
        metadata={"source_file": "foo.md", "page": 5}
    )
    chunks = chunk_documents([doc])
    assert all(c.metadata["source_file"] == "foo.md" for c in chunks)


def test_chunker_handles_empty_list():
    chunks = chunk_documents([])
    assert chunks == []
