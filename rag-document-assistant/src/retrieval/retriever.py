"""Vector store wrapper."""
import os

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings


def get_retriever(k: int = 4):
    """Build a retriever from the persistent Chroma collection."""
    embeddings = OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    )
    vectordb = Chroma(
        persist_directory=os.getenv("CHROMA_DIR", "/app/chroma_db"),
        embedding_function=embeddings,
        collection_name="documents",
    )
    return vectordb.as_retriever(search_kwargs={"k": k})


def collection_count() -> int:
    """Return how many vectors are in the collection."""
    embeddings = OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    )
    vectordb = Chroma(
        persist_directory=os.getenv("CHROMA_DIR", "/app/chroma_db"),
        embedding_function=embeddings,
        collection_name="documents",
    )
    return vectordb._collection.count()
