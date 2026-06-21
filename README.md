# Learning Companion

AI-powered learning platform that transforms technical books into interactive, personalized learning experiences using RAG (Retrieval-Augmented Generation).

## Tech Stack

- **API:** FastAPI
- **Vector DB:** Qdrant
- **Relational DB:** PostgreSQL
- **Embeddings:** BGE-M3 (via sentence-transformers)
- **LLM:** Ollama (local) / OpenRouter (API)
- **Package Manager:** uv

## Quick Start

```bash
# 1. Start infrastructure
docker compose up -d qdrant postgres

# 2. Setup backend
cd backend
uv sync
cp .env.example .env   # edit values as needed

# 3. Run development server
uv run uvicorn app.main:app --reload
```

## Project Structure

```
learning-champion/
├── docker-compose.yml
├── backend/          # FastAPI RAG backend
│   ├── app/
│   │   ├── api/      # Route layer
│   │   ├── core/     # Config, exceptions, LLM client
│   │   ├── rag/      # Extraction, chunking, embeddings, retrieval, prompts
│   │   ├── services/ # Business orchestration
│   │   ├── db/       # Qdrant + Postgres + repositories
│   │   └── models/   # Pydantic request/response schemas
│   └── pyproject.toml
└── client/           # Future frontend
```
