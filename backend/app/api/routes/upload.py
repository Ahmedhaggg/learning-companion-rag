"""Upload routes — handles document upload and processing status."""

import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status

from app.models.upload import UploadResponse, BookInfo, ProcessingStatus
from app.db.repositories.book_repository import BookRepository
from app.tasks.document_tasks import process_document_job

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads" if os.path.exists("/app/uploads") else "uploads")


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    repo: BookRepository = Depends()
):
    """Upload a PDF/EPUB book for processing."""
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in [".pdf", ".epub"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only PDF and EPUB files are supported."
        )

    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Save the file to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )

    # Generate a clean title from the filename
    book_title = os.path.splitext(file.filename)[0].replace("_", " ").replace("-", " ").title()

    try:
        # Create book record in database
        book = await repo.create_book(
            title=book_title,
            file_url=file_path
        )

        # Dispatch background job to Celery
        process_document_job.delay(book.id, file_path, book.title)

        return UploadResponse(
            message="Document uploaded successfully and is being processed in the background.",
            book_id=book.id,
            status=book.status
        )
    except Exception as e:
        # Cleanup saved file on database errors
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )


@router.get("/books/{book_id}", response_model=BookInfo)
async def get_book(book_id: int, repo: BookRepository = Depends()):
    """Get details of a specific book."""
    book = await repo.get_book(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    return BookInfo(
        id=book.id,
        title=book.title,
        author=book.author,
        total_chapters=book.total_chapters,
        status=book.status
    )


@router.get("/books/{book_id}/status", response_model=ProcessingStatus)
async def get_processing_status(book_id: int, repo: BookRepository = Depends()):
    """Get the processing status of an uploaded book."""
    book = await repo.get_book(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    return ProcessingStatus(
        book_id=book.id,
        status=book.status,
        chapters_processed=0
    )
