"""Upload routes — handles document upload and processing status."""

from fastapi import APIRouter, UploadFile, File

from app.models.upload import UploadResponse, BookInfo, ProcessingStatus

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a PDF/EPUB book for processing."""
    raise NotImplementedError


@router.get("/books", response_model=list[BookInfo])
async def list_books():
    """List all uploaded books."""
    raise NotImplementedError


@router.get("/books/{book_id}", response_model=BookInfo)
async def get_book(book_id: int):
    """Get details of a specific book."""
    raise NotImplementedError


@router.get("/books/{book_id}/status", response_model=ProcessingStatus)
async def get_processing_status(book_id: int):
    """Get the processing status of an uploaded book."""
    raise NotImplementedError
