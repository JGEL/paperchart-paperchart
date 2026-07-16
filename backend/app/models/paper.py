import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import JSON, BigInteger, DateTime, Enum, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.extraction.metadata import DocumentType, MetadataStatus


class PaperStatus(StrEnum):
    UPLOADED = "uploaded"
    PARSING = "parsing"
    PARSED = "parsed"
    FAILED = "failed"


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    filename: Mapped[str] = mapped_column(String(255))
    original_filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    storage_path: Mapped[str] = mapped_column(String(1024))
    status: Mapped[PaperStatus] = mapped_column(
        Enum(PaperStatus, native_enum=False), default=PaperStatus.UPLOADED
    )

    document_type: Mapped[DocumentType] = mapped_column(
        Enum(DocumentType, native_enum=False), default=DocumentType.UNKNOWN
    )
    page_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    authors: Mapped[list[str]] = mapped_column(JSON, default=list)
    doi: Mapped[str | None] = mapped_column(String(255), nullable=True)
    journal: Mapped[str | None] = mapped_column(String(500), nullable=True)
    publication_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    abstract: Mapped[str | None] = mapped_column(Text, nullable=True)
    language: Mapped[str | None] = mapped_column(String(32), nullable=True)
    version_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_status: Mapped[MetadataStatus] = mapped_column(
        Enum(MetadataStatus, native_enum=False), default=MetadataStatus.MISSING
    )
    metadata_sources: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    metadata_confidence: Mapped[dict[str, float]] = mapped_column(JSON, default=dict)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
