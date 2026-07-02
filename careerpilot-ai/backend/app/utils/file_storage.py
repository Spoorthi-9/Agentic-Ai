"""Local file storage helpers for uploaded resumes."""
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings

ALLOWED_EXTENSIONS = {".pdf"}


def save_upload(file: UploadFile, user_id: int) -> str:
    """Persist an uploaded resume to disk and return the stored file path."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '{suffix}'. Only PDF resumes are accepted.")

    upload_dir = Path(settings.UPLOAD_DIR) / f"user_{user_id}"
    upload_dir.mkdir(parents=True, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}{suffix}"
    dest_path = upload_dir / unique_name

    with dest_path.open("wb") as out_file:
        content = file.file.read()
        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
        if len(content) > max_bytes:
            raise ValueError(f"File exceeds max upload size of {settings.MAX_UPLOAD_MB}MB")
        out_file.write(content)

    return str(dest_path)
