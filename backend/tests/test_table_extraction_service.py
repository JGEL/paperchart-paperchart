import uuid
from pathlib import Path
from types import SimpleNamespace

from app.extraction.tables import ExtractedTableData
from app.services import table_extraction
from app.services.table_extraction import TableExtractionService


class FakePaperRepository:
    def __init__(self, paper: SimpleNamespace) -> None:
        self.paper = paper

    def get_by_id(self, paper_id: uuid.UUID) -> SimpleNamespace | None:
        if paper_id == self.paper.id:
            return self.paper
        return None


class FakeTableRepository:
    def __init__(self) -> None:
        self.saved = []

    def replace_for_paper(self, paper_id: uuid.UUID, tables: list) -> list:
        self.saved = tables
        return tables

    def list_for_paper(self, paper_id: uuid.UUID) -> list:
        return self.saved


def test_extracts_and_preserves_table_traceability(tmp_path: Path, monkeypatch) -> None:
    paper_id = uuid.uuid4()
    pdf_path = tmp_path / "paper.pdf"
    pdf_path.write_bytes(b"%PDF-test")
    paper = SimpleNamespace(id=paper_id, storage_path=str(pdf_path))
    table_repository = FakeTableRepository()

    monkeypatch.setattr(
        table_extraction,
        "extract_tables",
        lambda content: [
            ExtractedTableData(
                page_number=2,
                table_index=0,
                bbox=[10.0, 20.0, 300.0, 180.0],
                row_count=2,
                column_count=2,
                cells=[["Group", "Mean"], ["Control", "12.4"]],
            )
        ],
    )

    service = TableExtractionService(
        paper_repository=FakePaperRepository(paper),
        table_repository=table_repository,
    )
    tables = service.extract(paper_id)

    assert len(tables) == 1
    assert tables[0].page_number == 2
    assert tables[0].bbox == [10.0, 20.0, 300.0, 180.0]
    assert tables[0].cells[1] == ["Control", "12.4"]
    assert tables[0].extraction_method == "pymupdf_native"
