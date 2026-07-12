"""Qdrant vector database client and collection management."""

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.core.config import settings
from app.models.chunk import VectorChunk

_qdrant_client: AsyncQdrantClient | None = None


def get_qdrant_client() -> AsyncQdrantClient:
    """Return a reusable AsyncQdrantClient (lazy-initialized)."""
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = AsyncQdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
    return _qdrant_client


class QdrantVectorStore:
    """Vector store abstraction for Qdrant."""

    def __init__(self):
        self.client = get_qdrant_client()
        self.collection_name = settings.QDRANT_COLLECTION_NAME

    async def init_store(self) -> None:
        """Ensure the vector collection exists."""
        collections_response = await self.client.get_collections()
        collection_names = [col.name for col in collections_response.collections]
        
        if self.collection_name not in collection_names:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=settings.EMBEDDING_DIMENSIONS,
                    distance=Distance.COSINE
                )
            )

    async def save_chunks(self, book_id: int, vector_chunks: list[VectorChunk]) -> None:
        """Insert document chunks with embeddings into Qdrant."""
        points = []
        for chunk in vector_chunks:
            payload = {
                "book_id": book_id,
                "chapter_id": chunk.chapter_id,
                "chapter_number": chunk.chapter_number,
                "chapter_title": chunk.chapter_title,
                "text": chunk.text,
                "chunk_index": chunk.chunk_index
            }
            points.append(
                PointStruct(
                    id=chunk.id,
                    vector=chunk.vector,
                    payload=payload
                )
            )
            
        if points:
            await self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

    async def search_chunks(
        self,
        query_vector: list[float],
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[dict]:
        """Search for the most similar chunks in the vector store."""
        qdrant_filter = None
        if filters:
            conditions = []
            for key, val in filters.items():
                conditions.append(
                    FieldCondition(
                        key=key,
                        match=MatchValue(value=val)
                    )
                )
            if conditions:
                qdrant_filter = Filter(must=conditions)
                
        results = await self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            query_filter=qdrant_filter
        )
        
        return [
            {
                "id": res.id,
                "score": res.score,
                "payload": res.payload
            }
            for res in results
        ]


# --- Module level wrapper functions for backward compatibility ---
_default_store = QdrantVectorStore()


async def init_qdrant() -> None:
    """Initialize the Qdrant client and ensure collections exist."""
    await _default_store.init_store()


async def insert_chunks(book_id: int | str, chunks: list[dict]) -> None:
    """Insert document chunks with embeddings into Qdrant."""
    vector_chunks = []
    for c in chunks:
        vector_chunks.append(
            VectorChunk(
                id=c["id"],
                text=c["metadata"]["text"],
                chapter_id=c["metadata"].get("chapter_id", 0),
                chapter_number=c["metadata"].get("chapter_number", 0),
                chapter_title=c["metadata"].get("chapter_title", ""),
                chunk_index=c["metadata"].get("chunk_index", 0),
                vector=c["vector"]
            )
        )
    # Convert book_id to int if possible
    numeric_book_id = book_id
    if isinstance(book_id, str) and book_id.isdigit():
        numeric_book_id = int(book_id)
        
    await _default_store.save_chunks(numeric_book_id, vector_chunks)


async def search_chunks(
    query_vector: list[float],
    top_k: int = 5,
    filters: dict | None = None,
) -> list[dict]:
    """Search for the most similar chunks in Qdrant."""
    return await _default_store.search_chunks(query_vector, top_k, filters)
