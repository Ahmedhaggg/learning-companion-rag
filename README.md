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

### 1. Configure Environment
Create a `.env` file inside the `backend/` directory:
```bash
cp backend/.env.example backend/.env
# Edit values as needed (defaults are pre-configured for Docker Compose)
```

### Option A: Run Everything via Docker Compose (Recommended)
This starts the backend, PostgreSQL database, and Qdrant vector database in containers:
```bash
# From the project root
docker compose up --build
```
* **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **Qdrant Dashboard**: [http://localhost:6333/dashboard](http://localhost:6333/dashboard)

---

### Option B: Run Locally for Development
If you want to run the FastAPI server directly on your host machine:

1. **Start the database services only**:
   ```bash
   docker compose up postgres qdrant -d
   ```
2. **Install backend dependencies**:
   ```bash
   cd backend
   uv sync
   ```
3. **Run the local development server**:
   ```bash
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
