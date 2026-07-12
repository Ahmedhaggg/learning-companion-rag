"""CRUD operations for books and chapters."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime, timezone

from app.db.models import Book, Chapter


class BookRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_book(
        self,
        title: str,
        author: str | None = None,
        file_url: str | None = None,
    ) -> Book:
        """Persist a new book record."""
        book = Book(
            title=title,
            author=author,
            file_url=file_url,
            status="pending",
            created_at=datetime.now(timezone.utc),
        )
        self.session.add(book)
        await self.session.flush()
        await self.session.refresh(book)
        return book

    async def get_book(self, book_id: int) -> Book | None:
        """Fetch a single book by primary key."""
        result = await self.session.execute(select(Book).where(Book.id == book_id))
        return result.scalars().first()

    async def list_books(self) -> list[Book]:
        """Return all book records."""
        result = await self.session.execute(select(Book))
        return list(result.scalars().all())

    async def update_book_status(
        self,
        book_id: int,
        status: str,
    ) -> Book | None:
        """Update the processing status of a book."""
        result = await self.session.execute(select(Book).where(Book.id == book_id))
        book = result.scalars().first()
        if book:
            book.status = status
            await self.session.flush()
            await self.session.refresh(book)
        return book

    async def create_chapters(self, chapters: list[Chapter]) -> list[Chapter]:
        """Bulk insert chapters and return them."""
        self.session.add_all(chapters)
        await self.session.flush()
        for chap in chapters:
            await self.session.refresh(chap)
        return chapters

    async def get_book_chapters(self, book_id: int) -> list[Chapter]:
        """Fetch all chapters for a given book ordered by chapter number."""
        result = await self.session.execute(
            select(Chapter)
            .where(Chapter.book_id == book_id)
            .order_by(Chapter.chapter_number)
        )
        return list(result.scalars().all())

    async def save_chapters(self, book_id: int, sections: list[dict]) -> dict[int, int]:
        """Create chapters from extracted sections, save them to the DB, and return a mapping of chapter_number -> chapter_id."""
        db_chapters = [
            Chapter(
                book_id=book_id,
                chapter_number=sec["chapter_number"],
                title=sec["chapter_title"]
            )
            for sec in sections
        ]
        
        self.session.add_all(db_chapters)
        await self.session.flush()
        for chap in db_chapters:
            await self.session.refresh(chap)

        # Update parent book's total chapters count
        book = await self.get_book(book_id)
        if book:
            book.total_chapters = len(db_chapters)
            await self.session.flush()
            
        return {c.chapter_number: c.id for c in db_chapters}
