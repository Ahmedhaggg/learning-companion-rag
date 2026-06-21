"""Qdrant vector database client and collection management."""


async def init_qdrant() -> None:
    """Initialize the Qdrant client and ensure collections exist."""
    raise NotImplementedError


async def insert_chunks(book_id: str, chunks: list[dict]) -> None:
    """Insert document chunks with embeddings into Qdrant."""
    raise NotImplementedError


async def search_chunks(
    query_vector: list[float],
    top_k: int = 5,
    filters: dict | None = None,
) -> list[dict]:
    """Search for the most similar chunks in Qdrant."""
    raise NotImplementedError
