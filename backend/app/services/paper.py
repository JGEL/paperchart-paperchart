import hashlib
from pathlib import Path

from fastapi import UploadFile

from app.models.paper import Paper
from app.repositories.paper import PaperRepository
from app.storage.local import LocalPaperStorage


class InvalidPaperError(ValueError):
    pass


class PaperService:
    def __init__(
        self,
        repository: PaperRepository,
        storage: LocalPaperStorage,
        max_upload_bytes: int,
    ) -> None:
        self.repository = repository
        self.storage = storage
        self.max_upload_bytes = max_upload_bytes

    async def upload(self, upload: UploadFile) -> tuple[Paper, bool]:
        original_filename = Path(upload.filename or "paper.pdf").name
        if not original_filename.lower().endswith(".pdf"):
            raise InvalidPaperError("Only PDF files are accepted.")

        content = await upload.read(self.max_upload_bytes + 1)
        if not content:
            raise InvalidPaperError("The uploaded file is empty.")
        if len(content) > self.max_upload_bytes:
            raise InvalidPaperError("The uploaded PDF exceeds the configured size limit.")
        if not content.startswith(b"%PDF-"):
            raise InvalidPaperError("The uploaded file is not a valid PDF.")

        digest = hashlib.sha256(content).hexdigest()
        existing = self.repository.get_by_sha256(digest)
        if existing is not None:
            return existing, False

        path = self.storage.save(sha256=digest, content=content)
        paper = Paper(
            filename=path.name,
            original_filename=original_filename,
            mime_type="application/pdf",
            size_bytes=len(content),
            sha256=digest,
            storage_path=str(path),
        )
        return self.repository.add(paper), True
