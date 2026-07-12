"""Bookings routes — handles document upload, status, and retrieval."""

from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies.file_uploader import FileUploader
from app.db.unit_of_work import UnitOfWork, get_uow
from app.models.book import BookingResponse
from app.models.upload import UploadResponse, BookInfo, ProcessingStatus
from app.services.book_service import BookService

router = APIRouter()


@router.post("/bookings", response_model=UploadResponse)
async def upload_document(
    file_path: Annotated[str, Depends(FileUploader(folder="books"))],
    service: Annotated[BookService, Depends()],
):
    """Upload a PDF/EPUB book for processing."""
    return await service.upload_book(file_path)


@router.get("/bookings", response_model=list[BookingResponse])
async def get_books(service: Annotated[BookService, Depends()]):
    """List all books."""
    return await service.get_bookings()


@router.get("/bookings/{book_id}", response_model=BookInfo)
async def get_book(book_id: int, uow: Annotated[UnitOfWork, Depends(get_uow)]):
    """Get details of a specific book."""
    book = await uow.books.get_book(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found",
        )
    return BookInfo(
        id=book.id,
        title=book.title,
        author=book.author,
        total_chapters=book.total_chapters,
        status=book.status,
    )


@router.get("/bookings/{book_id}/status", response_model=ProcessingStatus)
async def get_processing_status(book_id: int, uow: Annotated[UnitOfWork, Depends(get_uow)]):
    """Get the processing status of an uploaded book."""
    book = await uow.books.get_book(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found",
        )
    return ProcessingStatus(
        book_id=book.id,
        status=book.status,
        chapters_processed=0,
    )