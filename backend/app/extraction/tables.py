from dataclasses import dataclass
from typing import Any

import fitz


@dataclass(frozen=True)
class ExtractedTableData:
    page_number: int
    table_index: int
    bbox: list[float]
    row_count: int
    column_count: int
    cells: list[list[str | None]]
    extraction_method: str = "pymupdf_native"
    confidence: float = 0.8


def extract_tables(content: bytes) -> list[ExtractedTableData]:
    document = fitz.open(stream=content, filetype="pdf")
    results: list[ExtractedTableData] = []

    try:
        for page_index, page in enumerate(document):
            finder: Any = page.find_tables()
            for table_index, table in enumerate(finder.tables):
                cells = _normalise_cells(table.extract())
                row_count = len(cells)
                column_count = max((len(row) for row in cells), default=0)
                bbox = [float(value) for value in table.bbox]
                results.append(
                    ExtractedTableData(
                        page_number=page_index + 1,
                        table_index=table_index,
                        bbox=bbox,
                        row_count=row_count,
                        column_count=column_count,
                        cells=cells,
                    )
                )
    finally:
        document.close()

    return results


def _normalise_cells(rows: list[list[Any]]) -> list[list[str | None]]:
    return [[None if value is None else str(value).strip() for value in row] for row in rows]
