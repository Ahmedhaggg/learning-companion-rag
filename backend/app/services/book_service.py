"""Business logic for book operations."""

import os
from typing import Annotated
from fastapi import Depends
from app.db.unit_of_work import UnitOfWork, get_uow
from app.models.upload import UploadResponse
from app.tasks.document_tasks import process_document_job


class BookService:
    def __init__(self, uow: Annotated[UnitOfWork, Depends(get_uow)]):
        self.uow = uow

    async def get_bookings(self):
        """Retrieve all bookings from the database."""
        return await self.uow.books.list_books()

    async def upload_book(self, file_path: str) -> UploadResponse:
        """
        Create a book record in the database and dispatch the
        background ingestion job.  Returns a response DTO that the
        route can return directly.
        """
        filename = os.path.basename(file_path)
        book_title = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()

        try:
            book = await self.uow.books.create_book(title=book_title, file_url=file_path)
            process_document_job.delay(book.id, file_path, book.title)
            return UploadResponse(
                message="Document uploaded successfully and is being processed in the background.",
                book_id=book.id,
                status=book.status,
            )
        except Exception as e:
            # Cleanup the file if the DB transaction failed
            if os.path.exists(file_path):
                os.remove(file_path)
            raise e