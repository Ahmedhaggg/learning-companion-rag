import pytest
from unittest.mock import patch, MagicMock
from app.rag.chunking import chunk_text, chunk_by_chapters
from app.rag.extraction import extract_from_pdf
from app.services.ingestion_service import process_document
from app.db.models import Book


def test_chunk_text_basic():
    """Verify that chunk_text splits clean character-based sliding windows."""
    text = "This is a clean sentence for testing chunk text splitter."
    # Chunk size of 15, overlap of 5
    chunks = chunk_text(text, chunk_size=15, overlap=5)
    assert len(chunks) > 0
    for c in chunks:
        assert len(c) <= 25  # allow some slack for whitespace boundary search


def test_chunk_by_chapters():
    """Verify that chunk_by_chapters respects boundaries between chapters."""
    sections = [
        {"chapter_number": 1, "chapter_title": "Intro", "text": "Hello world from chapter one. Nice to meet you."},
        {"chapter_number": 2, "chapter_title": "Setup", "text": "Install dependencies now."}
    ]
    chunks = chunk_by_chapters(sections, chunk_size=20, overlap=5)
    assert len(chunks) >= 2
    
    c1_chunks = [c for c in chunks if c["chapter_number"] == 1]
    c2_chunks = [c for c in chunks if c["chapter_number"] == 2]
    assert len(c1_chunks) > 0
    assert len(c2_chunks) > 0
    assert "chapter one" in "".join([c["text"] for c in c1_chunks])
    assert "Install" in "".join([c["text"] for c in c2_chunks])


@patch("fitz.open")
def test_extract_pdf_with_toc(mock_fitz_open):
    """Test extraction when table of contents is present in PDF."""
    mock_doc = MagicMock()
    mock_doc.get_toc.return_value = [
        [1, "Chapter 1: Welcome", 1],
        [1, "Chapter 2: Core Concepts", 3]
    ]
    mock_doc.page_count = 4
    
    mock_pages = [MagicMock() for _ in range(4)]
    mock_pages[0].get_text.return_value = "Page 1 Text"
    mock_pages[1].get_text.return_value = "Page 2 Text"
    mock_pages[2].get_text.return_value = "Page 3 Text"
    mock_pages[3].get_text.return_value = "Page 4 Text"
    
    mock_doc.load_page.side_effect = lambda idx: mock_pages[idx]
    mock_fitz_open.return_value = mock_doc
    
    sections = extract_from_pdf("dummy.pdf")
    assert len(sections) == 2
    assert sections[0]["chapter_title"] == "Chapter 1: Welcome"
    assert "Page 1 Text" in sections[0]["text"]
    assert "Page 2 Text" in sections[0]["text"]
    assert sections[1]["chapter_title"] == "Chapter 2: Core Concepts"
    assert "Page 3 Text" in sections[1]["text"]
    assert "Page 4 Text" in sections[1]["text"]


@pytest.mark.asyncio
async def test_process_document_pipeline():
    """Test full process_document orchestration pipeline using decoupled interfaces."""
    from unittest.mock import AsyncMock
    
    mock_repo = MagicMock()
    mock_repo.save_chapters = AsyncMock(return_value={1: 101})
    
    mock_vector_store = MagicMock()
    mock_vector_store.save_chunks = AsyncMock()
    
    mock_extractor = MagicMock()
    mock_extractor.extract.return_value = [
        {"chapter_number": 1, "chapter_title": "Chapter 1", "text": "This is chapter 1 text content."}
    ]
    
    mock_embedding_service = MagicMock()
    mock_embedding_service.embed_documents = AsyncMock(return_value=[[0.1] * 1024])
    
    res = await process_document(
        book_id=1,
        file_path="dummy.pdf",
        book_title="Test Book",
        book_repo=mock_repo,
        vector_store=mock_vector_store,
        extractor=mock_extractor,
        embedding_service=mock_embedding_service
    )
    
    assert res["book_id"] == 1
    assert res["total_chapters"] == 1
    assert res["total_chunks"] == 1
    
    mock_repo.save_chapters.assert_called_once()
    mock_vector_store.save_chunks.assert_called_once()
    mock_extractor.extract.assert_called_once_with("dummy.pdf")
    mock_embedding_service.embed_documents.assert_called_once()
