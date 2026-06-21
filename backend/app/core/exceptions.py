"""
app.core.exceptions
~~~~~~~~~~~~~~~~~~~~

Custom exception hierarchy for the Learning-Champion backend and a
helper that registers FastAPI exception handlers.
"""

from fastapi import FastAPI


class DocumentNotFoundError(Exception):
    """Raised when a requested document cannot be found."""
    pass


class DocumentProcessingError(Exception):
    """Raised when document ingestion or parsing fails."""
    pass


class EmbeddingFailedError(Exception):
    """Raised when embedding generation fails."""
    pass


class RetrievalError(Exception):
    """Raised when vector/document retrieval fails."""
    pass


class LLMConnectionError(Exception):
    """Raised when the LLM provider is unreachable or returns an error."""
    pass


class UnsupportedFileTypeError(Exception):
    """Raised when an uploaded file type is not supported."""
    pass


def register_exception_handlers(app: FastAPI) -> None:
    """Register custom exception handlers on the FastAPI application.

    Parameters
    ----------
    app:
        The FastAPI application instance.
    """
    pass
