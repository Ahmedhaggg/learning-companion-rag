"""Chapter-aware text splitting logic."""


def chunk_by_chapters(
    extracted_sections: list[dict],
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[dict]:
    """Split extracted sections into chunks respecting chapter boundaries.

    Args:
        extracted_sections: Sections produced by the extraction module.
        chunk_size: Maximum number of characters per chunk.
        overlap: Number of overlapping characters between consecutive chunks.

    Returns:
        A list of chunk dicts with text and metadata.
    """
    raise NotImplementedError


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[str]:
    """Split a plain text string into overlapping chunks.

    Args:
        text: The raw text to split.
        chunk_size: Maximum number of characters per chunk.
        overlap: Number of overlapping characters between consecutive chunks.

    Returns:
        A list of text chunks.
    """
    raise NotImplementedError
