"""Chapter-aware text splitting logic."""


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
    if not text or not text.strip():
        return []
    
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + chunk_size
        if end >= text_len:
            chunk_content = text[start:].strip()
            if chunk_content:
                chunks.append(chunk_content)
            break
            
        # Try to find a space or newline within the last 100 characters of the window to split cleanly
        split_point = end
        lookback_limit = max(start, end - 100)
        for i in range(end, lookback_limit, -1):
            if i < text_len and text[i] in (' ', '\n', '\r', '\t'):
                split_point = i
                break
        
        chunk_content = text[start:split_point].strip()
        if chunk_content:
            chunks.append(chunk_content)
            
        start = split_point - overlap
        if start >= split_point:
            start = split_point - 1
        if start < 0:
            start = 0
            
    return chunks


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
    all_chunks = []
    for section in extracted_sections:
        chap_num = section.get("chapter_number")
        chap_title = section.get("chapter_title")
        text = section.get("text", "")
        
        text_chunks = chunk_text(text, chunk_size, overlap)
        
        for idx, chunk_text_str in enumerate(text_chunks):
            all_chunks.append({
                "chapter_number": chap_num,
                "chapter_title": chap_title,
                "text": chunk_text_str,
                "chunk_index": idx
            })
            
    return all_chunks
