"""
Document ingestion pipeline.

Loads documents from a directory, chunks them, embeds them, and persists
to ChromaDB.

Usage:
    python -m src.ingestion.ingest --path /app/data/sample_docs
"""
import argparse
import os
from datetime import datetime
from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

from src.ingestion.chunker import chunk_documents
from src.ingestion.loaders import load_directory


def log(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}")


def ingest(source_path: str, chroma_dir: str, model: str) -> None:
    log(f"Loading documents from {source_path}")
    docs = load_directory(Path(source_path))
    if not docs:
        log("No documents found. Aborting.")
        return
    
    pages = len(docs)
    files = len({d.metadata.get("source_file") for d in docs})
    log(f"Loaded {files} files, {pages} pages total")
    
    log("Chunking with chunk_size=500, overlap=50")
    chunks = chunk_documents(docs)
    log(f"Created {len(chunks)} chunks")
    
    log("Embedding chunks (this may take a moment)...")
    embeddings = OpenAIEmbeddings(model=model)
    
    log(f"Persisting to ChromaDB at {chroma_dir}")
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=chroma_dir,
        collection_name="documents",
    )
    vectordb.persist()
    
    count = vectordb._collection.count()
    log(f"Done. Collection 'documents' now has {count} vectors.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True, help="Source directory")
    parser.add_argument("--chroma-dir", default=os.getenv("CHROMA_DIR", "/app/chroma_db"))
    parser.add_argument("--model", default=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))
    args = parser.parse_args()
    
    ingest(args.path, args.chroma_dir, args.model)


if __name__ == "__main__":
    main()
