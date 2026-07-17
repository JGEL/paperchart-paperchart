import uuid
from pathlib import Path

from app.extraction.tables import extract_tables
from app.models.extracted_table import ExtractedTable
from app.normalization.tables import analyse_table, analysis_to_dict
from app.repositories.extracted_table import ExtractedTableRepository
from app.repositories.paper import PaperRepository


class PaperNotFoundError(LookupError):
    pass


class StoredPaperMissingError(FileNotFoundError):
    pass


class TableExtractionService:
    def __init__(
        self,
        paper_repository: PaperRepository,
        table_repository: ExtractedTableRepository,
    ) -> None:
        self.paper_repository = paper_repository
        self.table_repository = table_repository

    def extract(self, paper_id: uuid.UUID) -> list[ExtractedTable]:
        paper = self.paper_repository.get_by_id(paper_id)
        if paper is None:
            raise PaperNotFoundError

        path = Path(paper.storage_path)
        if not path.is_file():
            raise StoredPaperMissingError

        extracted = extract_tables(path.read_bytes())
        tables = [
            ExtractedTable(
                paper_id=paper.id,
                page_number=item.page_number,
                table_index=item.table_index,
                bbox=item.bbox,
                row_count=item.row_count,
                column_count=item.column_count,
                cells=item.cells,
                extraction_method=item.extraction_method,
                confidence=item.confidence,
                analysis=analysis_to_dict(analyse_table(item.cells)),
            )
            for item in extracted
        ]
        return self.table_repository.replace_for_paper(paper.id, tables)

    def list(self, paper_id: uuid.UUID) -> list[ExtractedTable]:
        if self.paper_repository.get_by_id(paper_id) is None:
            raise PaperNotFoundError
        return self.table_repository.list_for_paper(paper_id)
