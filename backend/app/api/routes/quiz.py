"""Quiz and Flashcard routes — handles quiz generation, flashcard creation, and chapter summaries."""

from fastapi import APIRouter

from app.models.quiz import (
    QuizRequest,
    QuizResponse,
    FlashcardRequest,
    FlashcardResponse,
)

router = APIRouter()


@router.post("/quiz", response_model=QuizResponse)
async def generate_quiz(request: QuizRequest):
    """Generate a quiz from book content on a given topic."""
    raise NotImplementedError


@router.post("/flashcards", response_model=FlashcardResponse)
async def generate_flashcards(request: FlashcardRequest):
    """Generate flashcards from book content on a given topic."""
    raise NotImplementedError


@router.get("/books/{book_id}/chapters/{chapter_id}/summary")
async def get_chapter_summary(book_id: int, chapter_id: int):
    """Generate or retrieve a summary for a specific chapter."""
    raise NotImplementedError
