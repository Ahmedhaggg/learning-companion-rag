"""
app.core.config
~~~~~~~~~~~~~~~~

Application-wide configuration via Pydantic Settings.

Reads all required environment variables (or from a `.env` file) and
exposes them through a single `settings` singleton used across the
application.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env")

    # ── Qdrant vector store ──────────────────────────────────────────
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION_NAME: str = "documents"

    # ── PostgreSQL ───────────────────────────────────────────────────
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "learning_champion"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""

    # ── Redis ────────────────────────────────────────────────────────
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    @property
    def CELERY_BROKER_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    # ── Embedding model ──────────────────────────────────────────────
    EMBEDDING_MODEL: str = "embed-english-v3.0"
    EMBEDDING_DIMENSIONS: int = 1024
    COHERE_API_KEY: str = ""

    # ── LLM provider ────────────────────────────────────────────────
    LLM_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = ""

    # ── Chunking / retrieval ─────────────────────────────────────────
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 50
    RETRIEVAL_TOP_K: int = 5


settings: Settings = Settings()
