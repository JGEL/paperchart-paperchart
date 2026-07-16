import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.extraction.metadata import DocumentType, MetadataStatus
from app.models.paper import PaperStatus


class PaperRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    original_filename: str
    mime_type: str
    size_bytes: int
    sha256: str
    status: PaperStatus
    document_type: DocumentType
    page_count: int | None
    title: str | None
    authors: list[str]
    doi: str | None
    journal: str | None
    publication_year: int | None
    abstract: str | None
    language: str | None
    version_label: str | None
    metadata_status: MetadataStatus
    metadata_sources: dict[str, Any]
    metadata_confidence: dict[str, float]
    created_at: datetime
    updated_at: datetime
