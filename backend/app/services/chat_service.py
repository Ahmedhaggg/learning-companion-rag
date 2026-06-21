"""Orchestrates the RAG chat flow: retrieval + LLM generation."""


async def chat_with_book(query: str, book_id: str | None = None) -> str:
    """Retrieve relevant context and generate an LLM response."""
    raise NotImplementedError
