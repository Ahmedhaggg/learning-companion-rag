"""Orchestrates the document ingestion pipeline: extraction, chunking, embedding, and storage."""


async def process_document(file_path: str, book_title: str) -> dict:
    """Process an uploaded document through the ingestion pipeline."""
    raise NotImplementedError
