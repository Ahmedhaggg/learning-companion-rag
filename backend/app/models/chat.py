"""Pydantic schemas for chat endpoints."""

from pydantic import BaseModel


class ChatRequest(BaseModel):
    """Incoming chat request from a user."""

    query: str
    book_id: int | None = None


class ChatResponse(BaseModel):
    """Chat response with answer and source references."""

    answer: str
    sources: list[dict] = []
