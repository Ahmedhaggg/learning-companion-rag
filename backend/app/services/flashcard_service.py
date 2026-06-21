"""Orchestrates flashcard generation from book context via RAG."""


async def generate_flashcards(
    topic: str,
    book_id: str | None = None,
    num_cards: int = 10,
) -> list[dict]:
    """Generate flashcards from book context."""
    raise NotImplementedError
