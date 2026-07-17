import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExtractedTableRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    paper_id: uuid.UUID
    page_number: int
    table_index: int
    bbox: list[float]
    row_count: int
    column_count: int
    cells: list[list[str | None]]
    extraction_method: str
    confidence: float
    analysis: dict[str, object] | None
    created_at: datetime
