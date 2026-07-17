import uuid

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.extracted_table import ExtractedTable


class ExtractedTableRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_for_paper(
        self, paper_id: uuid.UUID, tables: list[ExtractedTable]
    ) -> list[ExtractedTable]:
        self.session.execute(delete(ExtractedTable).where(ExtractedTable.paper_id == paper_id))
        self.session.add_all(tables)
        self.session.commit()
        for table in tables:
            self.session.refresh(table)
        return tables

    def list_for_paper(self, paper_id: uuid.UUID) -> list[ExtractedTable]:
        statement = (
            select(ExtractedTable)
            .where(ExtractedTable.paper_id == paper_id)
            .order_by(ExtractedTable.page_number, ExtractedTable.table_index)
        )
        return list(self.session.scalars(statement))
