"""Celery background tasks for document processing."""

import logging
from app.core.celery_app import celery_app, async_task
from app.db.postgres import async_session_factory
from app.db.repositories.book_repository import BookRepository
from app.services.upload_service import process_document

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

    async with async_session_factory() as session:
        repo = BookRepository(session)
        await repo.update_book_status(book_id, "processing")

    try:
        # Call the document ingestion service
        await process_document(file_path, book_title)

        async with async_session_factory() as session:
            repo = BookRepository(session)
            await repo.update_book_status(book_id, "completed")

        logger.info(f"Successfully processed book_id={book_id}")

    except Exception as e:
        logger.error(f"Error processing book_id={book_id}: {str(e)}", exc_info=True)
        async with async_session_factory() as session:
            repo = BookRepository(session)
            await repo.update_book_status(book_id, "failed")
        raise e
