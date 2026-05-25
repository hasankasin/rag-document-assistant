"""The core RAG chain."""
import os

from langchain.chains import RetrievalQAWithSourcesChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from src.retrieval.retriever import get_retriever


SYSTEM_PROMPT = """You are a helpful assistant answering questions based on the provided context.

Rules:
1. Answer ONLY using information from the context below.
2. If the context doesn't contain the answer, say "I don't have that information in the documents."
3. Cite sources by referencing the file name in your answer.
4. Be concise but complete.

Context:
{summaries}

Question: {question}

Answer:"""


def build_chain(k: int = 4):
    """Build the RAG chain."""
    llm = ChatOpenAI(
        model=os.getenv("CHAT_MODEL", "gpt-4-turbo"),
        temperature=0,
    )
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT,
        input_variables=["summaries", "question"],
    )
    
    chain = RetrievalQAWithSourcesChain.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=get_retriever(k=k),
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True,
    )
    return chain


def answer(question: str, k: int = 4) -> dict:
    """Run the full RAG pipeline on a question."""
    chain = build_chain(k=k)
    result = chain({"question": question})
    
    # Format sources
    sources = []
    seen = set()
    for doc in result.get("source_documents", []):
        f = doc.metadata.get("source_file", "unknown")
        page = doc.metadata.get("page", 0)
        key = (f, page)
        if key not in seen:
            seen.add(key)
            sources.append({
                "file": f,
                "page": page,
                "excerpt": doc.page_content[:200] + "...",
            })
    
    return {
        "answer": result["answer"],
        "sources": sources,
    }
