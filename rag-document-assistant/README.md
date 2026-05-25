# RAG Document Assistant

> A complete Retrieval-Augmented Generation (RAG) system that ingests PDFs and documents, stores them in a vector database, and answers questions with cited sources. Built with LangChain, ChromaDB, and OpenAI.

![Architecture](docs/images/architecture.png)

---

## What This Project Demonstrates

The single most common pattern in production AI applications. This project shows:

- **Document ingestion pipeline** — PDF/text → chunks → embeddings
- **Vector database management** — ChromaDB with persistent storage
- **Semantic retrieval** — finding relevant context for any query
- **LLM with context** — prompt engineering for grounded answers
- **Source attribution** — every answer cites which document it came from
- **Streaming responses** — character-by-character output for UX
- **REST API + Web UI** — FastAPI backend, Streamlit frontend

## The Business Problem

Every company has dozens of internal documents — onboarding guides, technical specs, policies, FAQs. Finding information is painful:

- **New employees** search for "what's the WFH policy?" and dig through 6 PDFs
- **Support agents** need to quote exact policy language to customers
- **Sales reps** want to find the right product spec without bothering engineering

A general LLM like ChatGPT can't answer "what does *our company* allow?" — it has no access to internal docs. **RAG bridges that gap** by retrieving relevant chunks of your documents and feeding them to the LLM as context.

## Why RAG (Not Fine-Tuning)?

The fork in the road for any LLM-customization project:

**Fine-tuning:**
- Train the model on your data
- Expensive (~$1000s), slow (hours-days)
- Updates require retraining
- Hard to add citations
- Good for: changing the model's *style* or *behavior*

**RAG:**
- Embed your docs, look them up at query time
- Cheap, fast (seconds to add a new doc)
- Updates are instant
- Citations are natural (you know which doc was retrieved)
- Good for: adding *knowledge*

**For 90% of "make the LLM know our docs" use cases, RAG wins.** That's why every serious LLM application in production uses it.

## Tool Selection — Why Each Choice

### LangChain — Orchestration Framework

The most popular LLM framework. Provides abstractions for chains, agents, retrievers, prompts.

**Why LangChain:**
- Largest ecosystem (loaders for every file format, integrations with every vector DB)
- Built-in RAG patterns (RetrievalQA, ConversationalRetrievalChain)
- Standard interface across LLM providers (swap OpenAI ↔ Claude in one line)

**Why not LlamaIndex?** Both are great. LlamaIndex is more retrieval-focused; LangChain has broader agent support. For pure RAG, LlamaIndex is arguably cleaner. For mixing RAG with tools (like later projects), LangChain wins.

### ChromaDB — Vector Database

Vector databases store embeddings (high-dimensional vectors) and support similarity search.

**Why Chroma:**
- Embedded mode (no separate server) — perfect for portfolio projects
- Persistent storage on disk
- Simple Python API
- Free, open source

**Production alternatives:**
- **Pinecone** — managed, fast, expensive
- **Weaviate** — open source, more features, more complex
- **pgvector** — Postgres extension, good if you already have Postgres
- **Qdrant** — Rust-based, very fast

For learning: Chroma. For production: depends on scale and existing infrastructure.

### OpenAI Embeddings + GPT-4

`text-embedding-3-small` for embeddings (cheap, high quality), GPT-4 Turbo for generation.

**Why OpenAI?** Best quality-per-dollar in late 2025/early 2026. Embeddings are commodity now.

**Why not run local?** You can swap to `sentence-transformers` for embeddings and Llama/Mistral via Ollama for generation — the code supports it via env var. Cost: free. Quality: lower. Speed: depends on hardware.

### FastAPI — Backend API

Auto-generated OpenAPI docs, async support, Pydantic validation. The same reasoning as the Data Engineering projects.

### Streamlit — Frontend

Chat-style interface in Python. Auto-refresh, easy to deploy.

## Architecture Walkthrough

![Architecture](docs/images/architecture.png)

The system has two phases:

### Phase 1: Ingestion (one-time per document)

`src/ingestion/ingest.py`:
1. Load documents from a folder (PDF, .md, .txt)
2. Split into chunks (~500 tokens with overlap)
3. Embed each chunk via OpenAI
4. Store vectors + metadata in ChromaDB

This runs once when you add documents. Takes seconds to minutes depending on doc count.

### Phase 2: Query (every user question)

`src/retrieval/qa_chain.py`:
1. User asks a question via the API or UI
2. Embed the question (same model as ingestion)
3. Search ChromaDB for top-K most similar chunks (typically K=4)
4. Build a prompt: "Answer using these chunks: [chunks]. Question: [user]"
5. Stream the LLM response
6. Return answer + list of source documents

## Project Layout

```
rag-document-assistant/
├── README.md
├── docker-compose.yml
├── .env.example
├── data/
│   └── sample_docs/         # Sample PDFs/markdown for testing
├── src/
│   ├── ingestion/
│   │   ├── ingest.py        # Main ingestion script
│   │   ├── chunker.py       # Splitting logic
│   │   └── loaders.py       # File-type-specific loaders
│   ├── retrieval/
│   │   ├── qa_chain.py      # The RAG chain
│   │   └── retriever.py     # Vector store wrapper
│   ├── api/
│   │   ├── app.py           # FastAPI backend
│   │   └── schemas.py       # Pydantic models
│   └── ui/
│       └── streamlit_app.py # Web UI
├── chroma_db/               # Persistent vector store (gitignored)
├── notebooks/
│   └── retrieval_eval.ipynb # Evaluate retrieval quality
├── tests/
│   ├── test_chunker.py
│   └── test_retrieval.py
└── docs/images/
    └── architecture.png
```

## How to Run It

### Prerequisites
- Docker Compose
- OpenAI API key (or compatible)

### Step 1 — Configure
```bash
git clone https://github.com/YOUR_USERNAME/rag-document-assistant.git
cd rag-document-assistant
cp .env.example .env
# Edit .env: set OPENAI_API_KEY
```

### Step 2 — Start the Stack
```bash
docker compose up -d
```
Starts FastAPI on `:8000` and Streamlit on `:8501`.

### Step 3 — Ingest Sample Documents
```bash
docker compose exec api python -m src.ingestion.ingest --path /app/data/sample_docs
```
Output:
```
[14:30:01] Loading documents from /app/data/sample_docs
[14:30:02] Loaded 12 documents, 47 pages total
[14:30:02] Chunking with chunk_size=500, overlap=50
[14:30:03] Created 184 chunks
[14:30:03] Embedding chunks (batch_size=64)...
[14:30:18] Embedded 184 chunks in 14.7s
[14:30:18] Persisting to ChromaDB...
[14:30:19] Done. Collection 'documents' now has 184 vectors.
```

### Step 4 — Ask a Question via API
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the work from home policy?"}'
```

Response:
```json
{
  "answer": "According to the Employee Handbook, employees may work from home up to 3 days per week...",
  "sources": [
    {"file": "employee_handbook.pdf", "page": 12, "score": 0.89},
    {"file": "remote_work_policy.md", "page": 1, "score": 0.84}
  ],
  "tokens_used": 1247
}
```

### Step 5 — Use the Web UI
Visit `http://localhost:8501`. Chat interface, drag-and-drop new docs, see sources expanded.

## The Heart: The RAG Chain

The core code is short. Here's a simplified version:

```python
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.chat_models import ChatOpenAI
from langchain.chains import RetrievalQAWithSourcesChain

# 1. Load the vector store
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectordb = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)

# 2. Build retriever
retriever = vectordb.as_retriever(search_kwargs={"k": 4})

# 3. Build the chain
llm = ChatOpenAI(model="gpt-4-turbo", temperature=0, streaming=True)
chain = RetrievalQAWithSourcesChain.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=True,
)

# 4. Query
result = chain({"question": "What is the WFH policy?"})
print(result["answer"])
print(result["sources"])
```

That's the whole RAG pattern. Twenty lines. Everything else in the project is around it: ingestion pipeline, evaluation, the API, the UI.

## Chunking: The Most-Underrated Decision

Chunking is where most RAG systems silently fail. Bad chunking = bad retrieval = bad answers.

Three strategies the project supports:

1. **Fixed-size chunks** — split every N tokens. Simple, but breaks sentences mid-thought.
2. **Recursive character splitter** — try paragraph, then sentence, then word. The LangChain default.
3. **Semantic chunking** — use embeddings to find natural breakpoints. Best quality, slower.

The project defaults to strategy 2 with `chunk_size=500, chunk_overlap=50`. This is the safest default for general documents.

For specific document types, you'd tune:
- **Legal contracts:** larger chunks (1000+), respect section boundaries
- **Code:** chunk by function or class, not character count
- **Markdown:** chunk by H2/H3 headers

## Retrieval Quality Matters Most

The single biggest determinant of RAG quality is **whether you retrieved the right chunks**. The notebook `retrieval_eval.ipynb` helps you measure this:

- **Recall@K** — for known questions, is the right chunk in the top K results?
- **MRR** — Mean Reciprocal Rank, where the right chunk lands in the list

Run it on your domain. Tune `k`, chunk size, or try a different embedding model. Don't tune the LLM prompt — that's the smaller knob.

## What Would Be Different in Production

This is a learning artifact. Production RAG adds:

- **Re-ranking** — retrieve top 20, use a cross-encoder model to re-rank to top 4
- **Hybrid search** — combine semantic search (embeddings) with keyword search (BM25)
- **Query rewriting** — transform user questions into better search queries
- **Multi-query retrieval** — generate variations of the question, search all, merge
- **Caching** — embed the question, cache LLM responses
- **Observability** — LangSmith or Langfuse for tracing every chain
- **Evaluation pipeline** — automated quality checks on every deploy
- **Authentication** — who can see which documents (multi-tenant)
- **Document updates** — re-index when source docs change

But the core pattern stays the same. The difference between this and a production RAG is engineering rigor, not the algorithm.

## Related Articles

Coming soon as part of the AI Agent article series on the companion site:
- LLM Application Patterns
- Vector Databases
- RAG Quality Engineering
- LangChain vs LlamaIndex

## License

MIT.

---

**Built by Hasan · Part of a 5-project AI Agent portfolio.**
