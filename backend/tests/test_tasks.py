from unittest.mock import patch, mock_open, MagicMock, ANY
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.celery_app import celery_app
from app.db.postgres import get_session

client = TestClient(app)


@pytest.fixture(autouse=True)
def override_db():
    async def _override_get_session():
        yield MagicMock()
    app.dependency_overrides[get_session] = _override_get_session
    yield
    app.dependency_overrides.pop(get_session, None)


def test_celery_task_registration():
    """Verify that process_document_job task is registered under the expected name."""
    assert "app.tasks.document_tasks.process_document_job" in celery_app.tasks


@patch("app.api.routes.upload.process_document_job.delay")
@patch("app.api.routes.upload.BookRepository.create_book")
def test_upload_document_endpoint(mock_create_book, mock_delay):
    """Test that upload route saves file, creates DB record and delays task."""
    class MockBook:
        id = 42
        title = "Sample"
        status = "pending"

    mock_create_book.return_value = MockBook()

    # Send a dummy PDF file
    file_content = b"%PDF-1.4 mock pdf data"
    files = {"file": ("sample.pdf", file_content, "application/pdf")}

    # Mock os.makedirs and open to avoid writing to filesystem during tests
    with patch("os.makedirs"), patch("builtins.open", mock_open()):
        response = client.post("/api/upload", files=files)

    assert response.status_code == 200
    assert response.json()["book_id"] == 42
    assert response.json()["status"] == "pending"
    mock_create_book.assert_called_once()
    mock_delay.assert_called_once_with(42, ANY, "Sample")
