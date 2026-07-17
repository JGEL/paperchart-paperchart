import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.extracted_table import ExtractedTableRepository
from app.repositories.paper import PaperRepository
from app.schemas.extracted_table import ExtractedTableRead
from app.services.table_extraction import (
    PaperNotFoundError,
    StoredPaperMissingError,
    TableExtractionService,
)

router = APIRouter(prefix="/papers", tags=["tables"])


def get_table_extraction_service(
    session: Session = Depends(get_db),
) -> TableExtractionService:
    return TableExtractionService(
        paper_repository=PaperRepository(session),
        table_repository=ExtractedTableRepository(session),
    )


@router.post(
    "/{paper_id}/tables/extract",
    response_model=list[ExtractedTableRead],
)
def extract_paper_tables(
    paper_id: uuid.UUID,
    service: TableExtractionService = Depends(get_table_extraction_service),
) -> list[ExtractedTableRead]:
    try:
        tables = service.extract(paper_id)
    except PaperNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found."
        ) from exc
    except StoredPaperMissingError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The stored PDF file is missing.",
        ) from exc
    return [ExtractedTableRead.model_validate(table) for table in tables]


@router.get("/{paper_id}/tables", response_model=list[ExtractedTableRead])
def list_paper_tables(
    paper_id: uuid.UUID,
    service: TableExtractionService = Depends(get_table_extraction_service),
) -> list[ExtractedTableRead]:
    try:
        tables = service.list(paper_id)
    except PaperNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found."
        ) from exc
    return [ExtractedTableRead.model_validate(table) for table in tables]
