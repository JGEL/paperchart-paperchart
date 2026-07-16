from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.session import get_db
from app.repositories.paper import PaperRepository
from app.schemas.paper import PaperRead
from app.services.paper import InvalidPaperError, PaperService
from app.storage.local import LocalPaperStorage

router = APIRouter(prefix="/papers", tags=["papers"])


def get_paper_service(session: Session = Depends(get_db)) -> PaperService:
    settings = get_settings()
    return PaperService(
        repository=PaperRepository(session),
        storage=LocalPaperStorage(Path(settings.paper_storage_path)),
        max_upload_bytes=settings.max_upload_bytes,
    )


@router.post("", response_model=PaperRead, status_code=status.HTTP_201_CREATED)
async def upload_paper(
    response: Response,
    file: UploadFile = File(...),
    service: PaperService = Depends(get_paper_service),
) -> PaperRead:
    try:
        paper, created = await service.upload(file)
    except InvalidPaperError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc

    if not created:
        response.status_code = status.HTTP_200_OK
    return PaperRead.model_validate(paper)
