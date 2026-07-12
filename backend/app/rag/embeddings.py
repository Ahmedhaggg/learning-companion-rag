"""Cohere API embedding generation for text chunks."""

import cohere
from app.core.config import settings
from app.core.exceptions import EmbeddingFailedError

_client: cohere.Client | None = None


def _get_client() -> cohere.Client:
    """Return a reusable Cohere client instance (lazy-initialized)."""
    global _client
    if _client is None:
        if not settings.COHERE_API_KEY:
            raise EmbeddingFailedError("COHERE_API_KEY is not configured in settings.")
        _client = cohere.Client(api_key=settings.COHERE_API_KEY)
    return _client


def get_embedding(text: str, input_type: str = "search_document") -> list[float]:
    """Generate an embedding vector for a single text string using Cohere API.

    Args:
        text: The input text to embed.
        input_type: The type of input for Cohere v3 models ('search_document', 'search_query', etc.).

    Returns:
        A list of floats representing the embedding vector.
    """
    embeddings = get_embeddings_batch([text], input_type=input_type)
    if not embeddings:
        raise EmbeddingFailedError("Failed to generate embedding: empty result list returned.")
    return embeddings[0]


def get_embeddings_batch(texts: list[str], input_type: str = "search_document") -> list[list[float]]:
    """Generate embedding vectors for a batch of text strings using Cohere API.

    Args:
        texts: A list of input texts to embed.
        input_type: The type of input for Cohere v3 models ('search_document', 'search_query', etc.).

    Returns:
        A list of embedding vectors, one per input text.
    """
    if not texts:
        return []

    try:
        client = _get_client()
        response = client.embed(
            texts=texts,
            model=settings.EMBEDDING_MODEL,
            input_type=input_type,
            embedding_types=["float"],
        )

        embeddings = response.embeddings.float_

        if not embeddings or len(embeddings) != len(texts):
            raise EmbeddingFailedError(
                f"Cohere API returned mismatched embeddings count: "
                f"expected {len(texts)}, got {len(embeddings) if embeddings else 0}"
            )

        return [list(emb) for emb in embeddings]
    except EmbeddingFailedError:
        raise
    except Exception as e:
        raise EmbeddingFailedError(f"Failed to generate embeddings via Cohere API: {str(e)}") from e


class EmbeddingService:
    """Service abstraction for generating document embeddings with automatic batching."""

    def __init__(self, batch_size: int = 96):
        self.batch_size = batch_size

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embedding vectors for a list of document strings, handling batching internally."""
        if not texts:
            return []
            
        embeddings = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]
            batch_embeddings = get_embeddings_batch(batch, input_type="search_document")
            embeddings.extend(batch_embeddings)
            
        return embeddings
