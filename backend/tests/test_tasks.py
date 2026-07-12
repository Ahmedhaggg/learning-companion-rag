from unittest.mock import patch, mock_open, MagicMock, AsyncMock, ANY
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.celery_app import celery_app
from app.db.unit_of_work import get_uow, UnitOfWork

client = TestClient(app)


@pytest.fixture(autouse=True)
def override_db():
    mock_session = MagicMock()
    mock_uow = UnitOfWork.__new__(UnitOfWork)
    mock_uow.session = mock_session
    mock_uow.books = AsyncMock()

    async def _override_get_uow():
        yield mock_uow

    app.dependency_overrides[get_uow] = _override_get_uow
    yield mock_uow
    app.dependency_overrides.pop(get_uow, None)


def test_celery_task_registration():
    """Verify that process_document_job task is registered under the expected name."""
    assert "app.tasks.document_tasks.process_document_job" in celery_app.tasks


@patch("app.services.book_service.process_document_job.delay")
def test_upload_document_endpoint(mock_delay, override_db):
    """Test that upload route saves file, creates DB record and delays task."""
    mock_uow = override_db

    class MockBook:
        id = 42
        title = "Sample"
        status = "pending"

    mock_uow.books.create_book.return_value = MockBook()

    # Stub the FileUploader dependency so it returns a fixed path without disk I/O
    async def _stub_uploader():
        return "uploads/books/sample.pdf"

    from app.api.dependencies.file_uploader import FileUploader
    app.dependency_overrides[FileUploader(folder="books")] = _stub_uploader

    try:
        file_content = b"%PDF-1.4 mock pdf data"
        files = {"file": ("sample.pdf", file_content, "application/pdf")}
        response = client.post("/api/bookings", files=files)
    finally:
        app.dependency_overrides.pop(FileUploader(folder="books"), None)

    assert response.status_code == 200
    assert response.json()["book_id"] == 42
    assert response.json()["status"] == "pending"
    mock_uow.books.create_book.assert_called_once()
    mock_delay.assert_called_once_with(42, ANY, "Sample")
