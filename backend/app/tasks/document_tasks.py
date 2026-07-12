"""Celery background tasks for document processing."""

import logging
from app.core.celery_app import celery_app, async_task
from app.db.unit_of_work import UnitOfWork
from app.services.ingestion_service import process_document
from app.db.qdrant import QdrantVectorStore
from app.rag.extraction import DocumentExtractor
from app.rag.embeddings import EmbeddingService

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.document_tasks.process_document_job")
@async_task
async def process_document_job(book_id: int, file_path: str, book_title: str):
    """
    Background task to process document ingestion.
    Updates Book status, extracts text, generates chunks/embeddings,
    and stores them in PostgreSQL and Qdrant.
    """
    logger.info(f"Starting processing job for book_id={book_id}, title='{book_title}'")

    extractor = DocumentExtractor()
    embedding_service = EmbeddingService()
    vector_store = QdrantVectorStore()

    # Mark book as "processing" — single operation, auto-commits
    async with UnitOfWork.start_session() as uow:
        await uow.books.update_book_status(book_id, "processing")

    try:
        # Run the full ingestion pipeline inside a transaction —
        # chapter saves and vector upserts either all succeed or all rollback.
        async with UnitOfWork.start_transaction() as uow:
            await process_document(
                book_id=book_id,
                file_path=file_path,
                book_title=book_title,
                book_repo=uow.books,
                vector_store=vector_store,
                extractor=extractor,
                embedding_service=embedding_service
            )

        # Mark book as "completed" — single operation, auto-commits
        async with UnitOfWork.start_session() as uow:
            await uow.books.update_book_status(book_id, "completed")

        logger.info(f"Successfully processed book_id={book_id}")

    except Exception as e:
        logger.error(f"Error processing book_id={book_id}: {str(e)}", exc_info=True)
        async with UnitOfWork.start_session() as uow:
            await uow.books.update_book_status(book_id, "failed")
        raise e
