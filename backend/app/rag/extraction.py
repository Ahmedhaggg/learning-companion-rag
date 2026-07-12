"""Handles raw text extraction from uploaded documents (PDF, EPUB)."""

import os
import fitz


def _extract_document(file_path: str) -> list[dict]:
    """Helper function to extract text and chapters from a document using PyMuPDF."""
    doc = fitz.open(file_path)
    toc = doc.get_toc()
    
    # Filter level-1 chapters
    chapters_toc = [item for item in toc if item[0] == 1]
    
    sections = []
    
    if chapters_toc:
        # We have TOC chapters!
        for idx, (level, title, start_page) in enumerate(chapters_toc):
            start_idx = start_page - 1
            if idx + 1 < len(chapters_toc):
                end_idx = chapters_toc[idx + 1][2] - 1
            else:
                end_idx = doc.page_count
                
            chapter_text_parts = []
            for page_num in range(start_idx, end_idx):
                if 0 <= page_num < doc.page_count:
                    page = doc.load_page(page_num)
                    chapter_text_parts.append(page.get_text())
            
            sections.append({
                "chapter_number": idx + 1,
                "chapter_title": title.strip(),
                "text": "\n".join(chapter_text_parts)
            })
    else:
        # Fallback: segment by page blocks (every 10 pages)
        pages_per_chapter = 10
        total_pages = doc.page_count
        num_chapters = (total_pages + pages_per_chapter - 1) // pages_per_chapter
        
        for idx in range(num_chapters):
            start_idx = idx * pages_per_chapter
            end_idx = min(start_idx + pages_per_chapter, total_pages)
            
            chapter_text_parts = []
            for page_num in range(start_idx, end_idx):
                page = doc.load_page(page_num)
                chapter_text_parts.append(page.get_text())
                
            sections.append({
                "chapter_number": idx + 1,
                "chapter_title": f"Section {idx + 1} (Pages {start_idx + 1}-{end_idx})",
                "text": "\n".join(chapter_text_parts)
            })
            
    doc.close()
    return sections


def extract_from_pdf(file_path: str) -> list[dict]:
    """Extract text and metadata from a PDF file.

    Args:
        file_path: Absolute path to the PDF file.

    Returns:
        A list of dicts, each representing an extracted section.
    """
    return _extract_document(file_path)


def extract_from_epub(file_path: str) -> list[dict]:
    """Extract text and metadata from an EPUB file.

    Args:
        file_path: Absolute path to the EPUB file.

    Returns:
        A list of dicts, each representing an extracted section.
    """
    return _extract_document(file_path)


class DocumentExtractor:
    """Extractor abstraction that automatically routes to the appropriate parser by file extension."""

    def extract(self, file_path: str) -> list[dict]:
        """Extract text and metadata from a PDF or EPUB file."""
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext == ".pdf":
            return extract_from_pdf(file_path)
        elif file_ext == ".epub":
            return extract_from_epub(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
