"""Pydantic schemas for document upload endpoints."""

from pydantic import BaseModel


class UploadResponse(BaseModel):
    """Response returned after a document upload."""

    message: str
    book_id: int | None = None
    status: str


class BookInfo(BaseModel):
    """Detailed information about an uploaded book."""

    id: int
    title: str
    author: str | None = None
    total_chapters: int
    status: str


class ProcessingStatus(BaseModel):
    """Current processing status of a book ingestion job."""

    book_id: int
    status: str
    chapters_processed: int = 0
