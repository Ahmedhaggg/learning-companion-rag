"""Orchestrates the document ingestion pipeline: extraction, chunking, embedding, and storage."""

import uuid
import logging
from app.core.config import settings
from app.rag.chunking import chunk_by_chapters
from app.db.repositories.book_repository import BookRepository
from app.db.qdrant import QdrantVectorStore
from app.rag.extraction import DocumentExtractor
from app.rag.embeddings import EmbeddingService
from app.models.chunk import VectorChunk

logger = logging.getLogger(__name__)


async def process_document(
    book_id: int,
    file_path: str,
    book_title: str,
    book_repo: BookRepository,
    vector_store: QdrantVectorStore,
    extractor: DocumentExtractor,
    embedding_service: EmbeddingService
) -> dict:
    """Process an uploaded document through the ingestion pipeline.

    1. Extract text and chapters.
    2. Save chapters in PostgreSQL database.
    3. Split text into chunks respecting chapter boundaries.
    4. Generate vector embeddings for each chunk.
    5. Save chunks and embeddings into Qdrant.
    """
    logger.info(f"Ingestion started for book_id={book_id}, path={file_path}")

    # Step 1: Extract chapters and text
    sections = extractor.extract(file_path)
    if not sections:
        raise ValueError("No text or chapters extracted from the document.")

    logger.info(f"Extracted {len(sections)} chapters/sections from book_id={book_id}")

    # Step 2: Save chapters to PostgreSQL and obtain mapping of chapter_number -> chapter_id
    chapter_num_to_id = await book_repo.save_chapters(book_id, sections)

    # Step 3: Chunking
    chunks = chunk_by_chapters(
        sections,
        chunk_size=settings.CHUNK_SIZE,
        overlap=settings.CHUNK_OVERLAP
    )
    logger.info(f"Split document into {len(chunks)} text chunks.")

    # Step 4 & 5: Generate Embeddings and Save to Qdrant
    if chunks:
        texts_to_embed = [c["text"] for c in chunks]
        embeddings = await embedding_service.embed_documents(texts_to_embed)

        # Prepare Domain DTO VectorChunk objects
        vector_chunks = []
        for chunk, vector in zip(chunks, embeddings):
            chap_id = chapter_num_to_id.get(chunk["chapter_number"])
            vector_chunks.append(
                VectorChunk(
                    id=str(uuid.uuid4()),
                    text=chunk["text"],
                    chapter_id=chap_id,
                    chapter_number=chunk["chapter_number"],
                    chapter_title=chunk["chapter_title"],
                    chunk_index=chunk["chunk_index"],
                    vector=vector
                )
            )

        await vector_store.save_chunks(book_id, vector_chunks)
        logger.info(f"Saved {len(vector_chunks)} chunks to vector database.")

    return {
        "book_id": book_id,
        "total_chapters": len(sections),
        "total_chunks": len(chunks)
    }
