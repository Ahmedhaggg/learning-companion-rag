"""Handles raw text extraction from uploaded documents (PDF, EPUB)."""


def extract_from_pdf(file_path: str) -> list[dict]:
    """Extract text and metadata from a PDF file.

    Args:
        file_path: Absolute path to the PDF file.

    Returns:
        A list of dicts, each representing an extracted section.
    """
    raise NotImplementedError


def extract_from_epub(file_path: str) -> list[dict]:
    """Extract text and metadata from an EPUB file.

    Args:
        file_path: Absolute path to the EPUB file.

    Returns:
        A list of dicts, each representing an extracted section.
    """
    raise NotImplementedError
