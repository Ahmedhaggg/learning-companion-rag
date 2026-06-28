"""Chat routes — handles interactive book conversations via RAG."""

from fastapi import APIRouter

from app.models.chat import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat_with_book(request: ChatRequest):
    """Ask a question about an uploaded book using RAG."""
    book = repositories.book_repository.get_book(request.book_id)
