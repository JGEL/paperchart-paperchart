import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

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
    created_at: datetime
    updated_at: datetime
