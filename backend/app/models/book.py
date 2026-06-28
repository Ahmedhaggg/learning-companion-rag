
from pydantic import BaseModel


class BookingResponse(BaseModel) :
    """Response model for book details."""
    id: int
    title: str