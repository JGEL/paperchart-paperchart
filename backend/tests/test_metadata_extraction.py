import fitz

from app.extraction.metadata import DocumentType, MetadataStatus, extract_metadata


def make_pdf(text: str, *, title: str = "", author: str = "") -> bytes:
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.set_metadata({"title": title, "author": author})
    content = document.tobytes()
    document.close()
    return content


def test_extracts_optional_metadata_from_draft() -> None:
    content = make_pdf(
        "DRAFT\n"
        "Effects of structured exercise\n"
        "Jane Doe, John Smith\n"
        "Abstract\n"
        "This draft evaluates a structured exercise intervention in adults "
        "and reports preliminary outcomes.\n"
        "Introduction",
        title="Effects of structured exercise",
        author="Jane Doe; John Smith",
    )

    result = extract_metadata(content, "draft.pdf")

    assert result.document_type == DocumentType.DRAFT
    assert result.title == "Effects of structured exercise"
    assert result.authors == ["Jane Doe", "John Smith"]
    assert result.doi is None
    assert result.journal is None
    assert result.page_count == 1
    assert result.metadata_status == MetadataStatus.PARTIAL
    assert result.sources["title"] == "pdf_metadata"


def test_incomplete_document_is_not_an_error() -> None:
    result = extract_metadata(make_pdf("Preliminary notes"), "notes.pdf")

    assert result.page_count == 1
    assert result.doi is None
    assert result.authors == []
    assert result.metadata_status in {MetadataStatus.MISSING, MetadataStatus.PARTIAL}
