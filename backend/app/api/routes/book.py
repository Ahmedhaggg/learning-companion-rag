from typing import Annotated
from fastapi import APIRouter, Depends
from app.models.book import BookingResponse
from app.services.book_service import BookService

router = APIRouter()


@router.get("/books", response_model=list[BookingResponse])
async def get_books(service: Annotated[BookService, Depends()]):
    """Endpoint to list all books."""
    return await service.get_bookings()

    