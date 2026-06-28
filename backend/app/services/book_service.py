from typing import Annotated
from fastapi import Depends
from app.db.repositories.book_repository import BookRepository

class BookService:
    def __init__(self, repo: Annotated[BookRepository, Depends()]):
        self.repo = repo

    async def get_bookings(self):
        """Retrieve all bookings from the database."""
        return await self.repo.list_books()