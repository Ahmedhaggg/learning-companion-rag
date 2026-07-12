"""
Generic file upload FastAPI dependency.

Provides a reusable, configurable dependency that handles multipart file
validation and disk-storage for any upload route. Routes declare which
sub-folder and allowed file extensions they accept.
"""

import os
from fastapi import UploadFile, File, HTTPException, status

BASE_UPLOAD_DIR = os.getenv(
    "UPLOAD_DIR",
    "/app/uploads" if os.path.exists("/app/uploads") else "uploads",
)


class FileUploader:
    """
    Reusable FastAPI dependency for file upload handling.

    Parameters
    ----------
    folder:
        Sub-directory inside BASE_UPLOAD_DIR where files will be stored.
        E.g. ``"books"``, ``"avatars"``, ``"attachments"``.
    allowed_extensions:
        Set of lowercase file extensions (including the dot) that are
        accepted by this uploader.  Defaults to PDF and EPUB.

    Usage
    -----
    Declare once on the endpoint via ``Annotated``:

    .. code-block:: python

        BookUpload = Annotated[str, Depends(FileUploader(folder="books"))]

        @router.post("/bookings")
        async def upload_book(file_path: BookUpload): ...
    """

    def __init__(
        self,
        folder: str,
        allowed_extensions: set[str] | None = None,
    ):
        self.upload_dir = os.path.join(BASE_UPLOAD_DIR, folder)
        self.allowed_extensions = allowed_extensions or {".pdf", ".epub"}

    async def __call__(self, file: UploadFile = File(...)) -> str:
        """Validate, store, and return the absolute path of the uploaded file."""
        file_ext = os.path.splitext(file.filename)[1].lower()

        if file_ext not in self.allowed_extensions:
            allowed = ", ".join(sorted(self.allowed_extensions))
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format. Allowed: {allowed}.",
            )

        os.makedirs(self.upload_dir, exist_ok=True)

        file_path = os.path.join(self.upload_dir, file.filename)
        try:
            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}",
            )

        return file_path
