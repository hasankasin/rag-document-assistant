"""File-type-specific document loaders."""
from pathlib import Path
from typing import List

from langchain.docstore.document import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader


def load_file(path: Path) -> List[Document]:
    """Load a single file based on extension."""
    suffix = path.suffix.lower()
    
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
    elif suffix in (".txt", ".md"):
        loader = TextLoader(str(path), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
    
    docs = loader.load()
    # Add filename to metadata
    for doc in docs:
        doc.metadata["source_file"] = path.name
    return docs


def load_directory(directory: Path) -> List[Document]:
    """Load all supported files from a directory."""
    docs = []
    for path in directory.rglob("*"):
        if path.is_file() and path.suffix.lower() in (".pdf", ".txt", ".md"):
            try:
                docs.extend(load_file(path))
            except Exception as e:
                print(f"  WARN: failed to load {path.name}: {e}")
    return docs
