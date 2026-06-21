"""Pydantic schemas for quiz and flashcard endpoints."""

from pydantic import BaseModel


class QuizRequest(BaseModel):
    """Incoming request to generate a quiz."""

    topic: str
    book_id: int | None = None
    num_questions: int = 10


class Question(BaseModel):
    """A single quiz question with multiple-choice options."""

    question: str
    options: list[str]
    correct_answer: int


class QuizResponse(BaseModel):
    """Response containing generated quiz questions."""

    questions: list[Question]


class FlashcardRequest(BaseModel):
    """Incoming request to generate flashcards."""

    topic: str
    book_id: int | None = None
    num_cards: int = 10


class Flashcard(BaseModel):
    """A single flashcard with front and back content."""

    front: str
    back: str


class FlashcardResponse(BaseModel):
    """Response containing generated flashcards."""

    flashcards: list[Flashcard]
