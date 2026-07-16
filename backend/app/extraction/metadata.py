import re
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

import fitz


class DocumentType(StrEnum):
    DRAFT = "draft"
    PREPRINT = "preprint"
    MANUSCRIPT = "manuscript"
    ARTICLE = "article"
    REPORT = "report"
    THESIS = "thesis"
    UNKNOWN = "unknown"


class MetadataStatus(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    MISSING = "missing"
    CONFLICTING = "conflicting"


@dataclass(slots=True)
class ExtractedMetadata:
    document_type: DocumentType = DocumentType.UNKNOWN
    page_count: int | None = None
    title: str | None = None
    authors: list[str] = field(default_factory=list)
    doi: str | None = None
    journal: str | None = None
    publication_year: int | None = None
    abstract: str | None = None
    language: str | None = None
    version_label: str | None = None
    metadata_status: MetadataStatus = MetadataStatus.MISSING
    sources: dict[str, str] = field(default_factory=dict)
    confidence: dict[str, float] = field(default_factory=dict)


_DOI_PATTERN = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.IGNORECASE)
_YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")
_DRAFT_MARKERS = ("draft", "working paper", "work in progress", "not for circulation")
_PREPRINT_MARKERS = ("preprint", "medrxiv", "biorxiv", "arxiv")
_MANUSCRIPT_MARKERS = ("manuscript", "submitted version", "author accepted manuscript")
_REPORT_MARKERS = ("technical report", "research report", "white paper")
_THESIS_MARKERS = ("doctoral thesis", "phd thesis", "master thesis", "dissertation")


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(value.split()).strip(" -|,")
    return cleaned or None


def _first_nonempty_lines(text: str, limit: int = 12) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()][:limit]


def _guess_title(
    pdf_title: str | None, first_page_text: str, filename: str
) -> tuple[str | None, str, float]:
    title = _clean(pdf_title)
    if title and title.lower() not in {"untitled", "microsoft word"} and len(title) >= 8:
        return title, "pdf_metadata", 0.95

    lines = _first_nonempty_lines(first_page_text)
    candidates = [line for line in lines[:6] if 12 <= len(line) <= 240]
    if candidates:
        candidate = max(candidates, key=len)
        return candidate, "page_1", 0.72

    stem = _clean(Path(filename).stem.replace("+", " ").replace("_", " "))
    return stem, "filename", 0.35 if stem else 0.0


def _guess_authors(
    pdf_author: str | None, first_page_text: str, title: str | None
) -> tuple[list[str], str, float]:
    author = _clean(pdf_author)
    if author:
        values = [item.strip() for item in re.split(r"[;,]", author) if item.strip()]
        return values, "pdf_metadata", 0.9

    lines = _first_nonempty_lines(first_page_text)
    if title in lines:
        start = lines.index(title) + 1
        possible = lines[start : start + 3]
    else:
        possible = lines[1:4]
    author_line = next(
        (
            line
            for line in possible
            if len(line) < 180
            and not _DOI_PATTERN.search(line)
            and not any(marker in line.lower() for marker in ("abstract", "introduction"))
        ),
        None,
    )
    if author_line and ("," in author_line or " and " in author_line.lower()):
        values = [item.strip() for item in re.split(r",|\band\b|&", author_line) if item.strip()]
        return values, "page_1", 0.55
    return [], "not_detected", 0.0


def _classify(
    text: str, has_doi: bool, journal: str | None
) -> tuple[DocumentType, str | None, float]:
    lowered = text.lower()
    for marker in _DRAFT_MARKERS:
        if marker in lowered:
            return DocumentType.DRAFT, marker, 0.96
    for marker in _PREPRINT_MARKERS:
        if marker in lowered:
            return DocumentType.PREPRINT, marker, 0.96
    for marker in _MANUSCRIPT_MARKERS:
        if marker in lowered:
            return DocumentType.MANUSCRIPT, marker, 0.9
    for marker in _THESIS_MARKERS:
        if marker in lowered:
            return DocumentType.THESIS, marker, 0.95
    for marker in _REPORT_MARKERS:
        if marker in lowered:
            return DocumentType.REPORT, marker, 0.9
    if has_doi or journal:
        return DocumentType.ARTICLE, None, 0.78
    return DocumentType.UNKNOWN, None, 0.3


def _metadata_status(metadata: ExtractedMetadata) -> MetadataStatus:
    detected = sum(
        value is not None and value != []
        for value in (
            metadata.title,
            metadata.authors,
            metadata.doi,
            metadata.journal,
            metadata.publication_year,
            metadata.abstract,
        )
    )
    if detected == 0:
        return MetadataStatus.MISSING
    if metadata.title and metadata.authors and (metadata.doi or metadata.journal):
        return MetadataStatus.COMPLETE
    return MetadataStatus.PARTIAL


def extract_metadata(content: bytes, filename: str) -> ExtractedMetadata:
    metadata = ExtractedMetadata()
    with fitz.open(stream=content, filetype="pdf") as document:
        metadata.page_count = document.page_count
        metadata.sources["page_count"] = "pdf_structure"
        metadata.confidence["page_count"] = 1.0

        pdf_metadata = document.metadata or {}
        first_page_text = document[0].get_text("text") if document.page_count else ""
        first_pages_text = "\n".join(
            document[index].get_text("text") for index in range(min(document.page_count, 3))
        )

    title, title_source, title_confidence = _guess_title(
        pdf_metadata.get("title"), first_page_text, filename
    )
    metadata.title = title
    if title:
        metadata.sources["title"] = title_source
        metadata.confidence["title"] = title_confidence

    authors, authors_source, authors_confidence = _guess_authors(
        pdf_metadata.get("author"), first_page_text, title
    )
    metadata.authors = authors
    if authors:
        metadata.sources["authors"] = authors_source
        metadata.confidence["authors"] = authors_confidence

    doi_match = _DOI_PATTERN.search(first_pages_text)
    if doi_match:
        metadata.doi = doi_match.group(0).rstrip(".,;)")
        metadata.sources["doi"] = "pages_1_3"
        metadata.confidence["doi"] = 0.98

    subject = _clean(pdf_metadata.get("subject"))
    keywords = _clean(pdf_metadata.get("keywords"))
    metadata.journal = subject if subject and len(subject) < 180 else None
    if metadata.journal:
        metadata.sources["journal"] = "pdf_metadata_subject"
        metadata.confidence["journal"] = 0.45

    year_candidates = _YEAR_PATTERN.findall(
        " ".join([pdf_metadata.get("creationDate", ""), first_page_text])
    )
    if year_candidates:
        metadata.publication_year = int(year_candidates[0])
        metadata.sources["publication_year"] = "pdf_metadata_or_page_1"
        metadata.confidence["publication_year"] = 0.55

    abstract_match = re.search(
        r"\babstract\b[:\s]*(.{80,2500}?)(?:\n\s*(?:keywords?|introduction|background)\b|$)",
        first_pages_text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if abstract_match:
        metadata.abstract = _clean(abstract_match.group(1))
        metadata.sources["abstract"] = "pages_1_3"
        metadata.confidence["abstract"] = 0.72

    classification_text = "\n".join(filter(None, [first_page_text, subject, keywords]))
    document_type, marker, confidence = _classify(
        classification_text, metadata.doi is not None, metadata.journal
    )
    metadata.document_type = document_type
    metadata.sources["document_type"] = "page_1_and_pdf_metadata"
    metadata.confidence["document_type"] = confidence
    metadata.version_label = marker
    if marker:
        metadata.sources["version_label"] = "page_1_or_pdf_metadata"
        metadata.confidence["version_label"] = confidence

    metadata.metadata_status = _metadata_status(metadata)
    return metadata
