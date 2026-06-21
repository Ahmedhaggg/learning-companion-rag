"""Orchestrates quiz generation from book context via RAG."""


async def generate_quiz(
    topic: str,
    book_id: str | None = None,
    num_questions: int = 10,
) -> list[dict]:
    """Generate quiz questions from book context."""
    raise NotImplementedError
