FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    langchain==0.1.5 \
    langchain-openai==0.0.5 \
    langchain-community==0.0.17 \
    chromadb==0.4.22 \
    openai==1.10.0 \
    pypdf==4.0.1 \
    tiktoken==0.5.2 \
    fastapi==0.109.0 \
    uvicorn[standard]==0.27.0 \
    streamlit==1.31.0 \
    pydantic==2.5.3 \
    python-dotenv==1.0.0 \
    requests==2.31.0

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
EXPOSE 8000 8501
