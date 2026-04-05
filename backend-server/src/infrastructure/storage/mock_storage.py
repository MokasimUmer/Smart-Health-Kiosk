"""
Mock file-storage service.

Simulates an S3 / Cloudinary upload by saving the file to a local
``uploads/`` directory and returning a fake URL.  Swap this out for a
real storage adapter in production.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

# Local directory where uploaded files are stored during development.
_UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads"


class MockStorageService:
    """Drop-in replacement for a real cloud-storage client."""

    def __init__(self, upload_dir: Path | None = None) -> None:
        self._dir = upload_dir or _UPLOAD_DIR
        self._dir.mkdir(parents=True, exist_ok=True)

    async def upload(self, filename: str, data: bytes) -> str:
        """
        Persist *data* and return a mock URL.

        Parameters
        ----------
        filename:
            Original filename from the upload (used for the extension).
        data:
            Raw file bytes.

        Returns
        -------
        str
            A fake URL pointing to the saved file.
        """
        ext = os.path.splitext(filename)[1] or ".bin"
        unique_name = f"{uuid.uuid4().hex}{ext}"
        path = self._dir / unique_name
        path.write_bytes(data)
        # In production this would be something like
        # https://s3.amazonaws.com/bucket/unique_name
        return f"http://localhost:8000/uploads/{unique_name}"
