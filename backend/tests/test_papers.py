from collections.abc import Generator
from pathlib import Path

import fitz
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.papers import get_paper_service
from app.db.base import Base
from app.main import app
from app.repositories.paper import PaperRepository
from app.services.paper import PaperService
from app.storage.local import LocalPaperStorage


def make_pdf(text: str = "Test paper") -> bytes:
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    content = document.tobytes()
    document.close()
    return content


@pytest.fixture
def client(tmp_path: Path) -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_service() -> Generator[PaperService, None, None]:
        with session_factory() as session:
            yield PaperService(
                repository=PaperRepository(session),
                storage=LocalPaperStorage(tmp_path / "papers"),
                max_upload_bytes=10 * 1024 * 1024,
            )

    app.dependency_overrides[get_paper_service] = override_service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_upload_pdf(client: TestClient) -> None:
    content = make_pdf("Scientific draft")

    response = client.post(
        "/api/v1/papers",
        files={"file": ("study.pdf", content, "application/pdf")},
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["original_filename"] == "study.pdf"
    assert payload["mime_type"] == "application/pdf"
    assert payload["size_bytes"] == len(content)
    assert payload["status"] == "parsed"
    assert len(payload["sha256"]) == 64


def test_duplicate_pdf_returns_existing_record(client: TestClient) -> None:
    content = make_pdf("Duplicate sicntific draft")
    files = {"file": ("study.pdf", content, "application/pdf")}
    first = client.post("/api/v1/papers", files=files)
    second = client.post("/api/v1/papers", files=files)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]


def test_rejects_non_pdf(client: TestClient) -> None:
    response = client.post(
        "/api/v1/papers",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Only PDF files are accepted."


def test_rejects_invalid_pdf_signature(client: TestClient) -> None:
    response = client.post(
        "/api/v1/papers",
        files={"file": ("fake.pdf", b"not a pdf", "application/pdf")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "The uploaded file is not a valid PDF."
