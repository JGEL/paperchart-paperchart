import re
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class TableFunction(StrEnum):
    STUDY_CHARACTERISTICS = "study_characteristics"
    POPULATION_CONTEXT = "population_context"
    INTERVENTION_EXPOSURE = "intervention_exposure"
    OUTCOMES = "outcomes"
    EFFECT_ESTIMATES = "effect_estimates"
    RISK_OF_BIAS = "risk_of_bias"
    CERTAINTY_OF_EVIDENCE = "certainty_of_evidence"
    SEARCH_STRATEGY = "search_strategy"
    ELIGIBILITY_CRITERIA = "eligibility_criteria"
    NARRATIVE_SYNTHESIS = "narrative_synthesis"
    META_ANALYSIS = "meta_analysis"
    GENERIC = "generic"
    UNKNOWN = "unknown"


class CellDataType(StrEnum):
    EMPTY = "empty"
    TEXT = "text"
    INTEGER = "integer"
    DECIMAL = "decimal"
    PERCENTAGE = "percentage"
    P_VALUE = "p_value"
    CONFIDENCE_INTERVAL = "confidence_interval"
    EFFECT_ESTIMATE = "effect_estimate"
    YEAR = "year"


@dataclass(frozen=True)
class ColumnAnalysis:
    column_index: int
    original_header: str | None
    header_rows: list[int]
    data_type: CellDataType
    semantic_role: str | None
    confidence: float
    source: str


@dataclass(frozen=True)
class TableAnalysis:
    table_function: TableFunction
    function_confidence: float
    header_row_count: int
    columns: list[ColumnAnalysis]
    notes: list[str]


_FUNCTION_RULES: dict[TableFunction, tuple[str, ...]] = {
    TableFunction.STUDY_CHARACTERISTICS: (
        "author",
        "study",
        "country",
        "design",
        "sample",
        "participants",
        "population",
    ),
    TableFunction.POPULATION_CONTEXT: (
        "population",
        "setting",
        "country",
        "age",
        "sex",
        "baseline",
    ),
    TableFunction.INTERVENTION_EXPOSURE: (
        "intervention",
        "exposure",
        "comparator",
        "control",
        "dose",
    ),
    TableFunction.OUTCOMES: (
        "outcome",
        "endpoint",
        "follow-up",
        "follow up",
        "measurement",
    ),
    TableFunction.EFFECT_ESTIMATES: (
        "odds ratio",
        "risk ratio",
        "hazard ratio",
        "effect estimate",
        "adjusted effect",
        "confidence interval",
        "95% ci",
        "adjusted",
    ),
    TableFunction.RISK_OF_BIAS: (
        "risk of bias",
        "bias",
        "randomization",
        "allocation",
        "blinding",
    ),
    TableFunction.CERTAINTY_OF_EVIDENCE: (
        "certainty",
        "grade",
        "quality of evidence",
        "imprecision",
        "inconsistency",
    ),
    TableFunction.SEARCH_STRATEGY: (
        "database",
        "search term",
        "query",
        "records identified",
    ),
    TableFunction.ELIGIBILITY_CRITERIA: (
        "inclusion",
        "exclusion",
        "eligibility",
        "criteria",
    ),
    TableFunction.NARRATIVE_SYNTHESIS: (
        "key findings",
        "conclusion",
        "summary",
        "notes",
    ),
    TableFunction.META_ANALYSIS: (
        "heterogeneity",
        "i²",
        "i2",
        "pooled",
        "forest",
        "subgroup",
    ),
}

_ROLE_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("study_identifier", ("author", "study", "citation", "reference")),
    ("publication_year", ("year", "publication year")),
    ("country", ("country", "location")),
    ("study_design", ("study design", "design")),
    ("population", ("population", "participants", "sample")),
    ("sample_size", ("sample size", "subjects", "participants", " n ", "n=")),
    ("intervention", ("intervention", "treatment")),
    ("exposure", ("exposure", "risk factor")),
    ("comparator", ("comparator", "control")),
    ("outcome", ("outcome", "endpoint")),
    ("follow_up", ("follow-up", "follow up", "duration")),
    ("effect_estimate", ("odds ratio", "risk ratio", "hazard ratio", "estimate")),
    ("confidence_interval", ("95% ci", "confidence interval", "ci")),
    ("p_value", ("p value", "p-value", "p=")),
    ("risk_of_bias", ("risk of bias", "bias")),
    ("certainty_of_evidence", ("certainty", "grade", "quality of evidence")),
    ("key_findings", ("key findings", "findings", "conclusion")),
)


def analyse_table(cells: list[list[Any]]) -> TableAnalysis:
    normalized = _rectangularize(cells)
    if not normalized:
        return TableAnalysis(
            table_function=TableFunction.UNKNOWN,
            function_confidence=0.0,
            header_row_count=0,
            columns=[],
            notes=["The table contains no cells."],
        )

    header_row_count = _detect_header_rows(normalized)
    headers = _compose_headers(normalized, header_row_count)
    data_rows = normalized[header_row_count:]
    columns = [
        _analyse_column(index, header, header_row_count, data_rows)
        for index, header in enumerate(headers)
    ]
    table_function, confidence = _classify_function(normalized, headers)

    notes: list[str] = []
    if header_row_count == 0:
        notes.append("No reliable header row was detected.")
    if table_function in {TableFunction.GENERIC, TableFunction.UNKNOWN}:
        notes.append("No specific table function was assigned with sufficient confidence.")

    return TableAnalysis(
        table_function=table_function,
        function_confidence=confidence,
        header_row_count=header_row_count,
        columns=columns,
        notes=notes,
    )


def analysis_to_dict(analysis: TableAnalysis) -> dict[str, Any]:
    return {
        "table_function": analysis.table_function.value,
        "function_confidence": analysis.function_confidence,
        "header_row_count": analysis.header_row_count,
        "columns": [
            {
                "column_index": column.column_index,
                "original_header": column.original_header,
                "header_rows": column.header_rows,
                "data_type": column.data_type.value,
                "semantic_role": column.semantic_role,
                "confidence": column.confidence,
                "source": column.source,
            }
            for column in analysis.columns
        ],
        "notes": analysis.notes,
    }


def _rectangularize(cells: list[list[Any]]) -> list[list[str | None]]:
    width = max((len(row) for row in cells), default=0)
    result: list[list[str | None]] = []
    for row in cells:
        normalized = [None if value is None else str(value).strip() for value in row]
        normalized.extend([None] * (width - len(normalized)))
        result.append(normalized)
    return result


def _detect_header_rows(rows: list[list[str | None]]) -> int:
    if not rows:
        return 0

    first_row = [value for value in rows[0] if value]
    if not first_row:
        return 0

    first_text_ratio = sum(
        _infer_cell_type(value) is CellDataType.TEXT for value in first_row
    ) / len(first_row)

    if first_text_ratio < 0.6:
        return 0

    header_row_count = 1

    # Solo consideramos encabezados multinivel cuando la primera fila
    # contiene etiquetas repetidas, normalmente producidas por celdas
    # combinadas que agrupan varias subcolumnas.
    normalized_first = [value.strip().lower() for value in first_row]
    has_grouped_headers = len(set(normalized_first)) < len(normalized_first)

    if not has_grouped_headers or len(rows) < 2:
        return header_row_count

    second_row = [value for value in rows[1] if value]
    if not second_row:
        return header_row_count

    second_types = [_infer_cell_type(value) for value in second_row]
    has_data_values = any(
        value_type
        in {
            CellDataType.INTEGER,
            CellDataType.DECIMAL,
            CellDataType.PERCENTAGE,
            CellDataType.P_VALUE,
            CellDataType.CONFIDENCE_INTERVAL,
            CellDataType.EFFECT_ESTIMATE,
            CellDataType.YEAR,
        }
        for value_type in second_types
    )

    if not has_data_values:
        header_row_count = 2

    return header_row_count


def _compose_headers(
    rows: list[list[str | None]],
    header_row_count: int,
) -> list[str | None]:
    width = len(rows[0]) if rows else 0

    if header_row_count == 0:
        return [None] * width

    headers: list[str | None] = []

    for column_index in range(width):
        parts: list[str] = []

        for row_index in range(header_row_count):
            value = rows[row_index][column_index]

            if value and value not in parts:
                parts.append(value)

        headers.append(" | ".join(parts) if parts else None)

    return headers


def _analyse_column(
    column_index: int,
    header: str | None,
    header_row_count: int,
    data_rows: list[list[str | None]],
) -> ColumnAnalysis:
    values = [row[column_index] for row in data_rows if row[column_index]]
    semantic_role, semantic_confidence = _semantic_role(header)
    inferred_types = [_infer_cell_type(value) for value in values]

    if semantic_role == "confidence_interval":
        inferred_types = [
            (
                CellDataType.CONFIDENCE_INTERVAL
                if value
                and re.fullmatch(
                    r"\s*[-+]?\d+(?:\.\d+)?\s*-\s*[-+]?\d+(?:\.\d+)?\s*",
                    value,
                )
                else inferred_type
            )
            for value, inferred_type in zip(values, inferred_types, strict=True)
        ]

    data_type = _dominant_type(inferred_types)
    type_confidence = _type_confidence(inferred_types, data_type)
    confidence = round(max(semantic_confidence, type_confidence * 0.65), 2)

    return ColumnAnalysis(
        column_index=column_index,
        original_header=header,
        header_rows=list(range(header_row_count)),
        data_type=data_type,
        semantic_role=semantic_role,
        confidence=confidence,
        source="deterministic_rules",
    )


def _classify_function(
    rows: list[list[str | None]], headers: list[str | None]
) -> tuple[TableFunction, float]:
    sample = " ".join(value.lower() for row in rows[: min(6, len(rows))] for value in row if value)
    sample = f"{' '.join(value.lower() for value in headers if value)} {sample}"
    scores: dict[TableFunction, int] = {}
    for function, keywords in _FUNCTION_RULES.items():
        scores[function] = sum(keyword in sample for keyword in keywords)
    best_function, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score == 0:
        return TableFunction.GENERIC, 0.25
    confidence = min(0.95, 0.45 + best_score * 0.12)
    return best_function, round(confidence, 2)


def _semantic_role(header: str | None) -> tuple[str | None, float]:
    if not header:
        return None, 0.0
    normalized = f" {header.lower()} "
    for role, keywords in _ROLE_RULES:
        if any(keyword in normalized for keyword in keywords):
            return role, 0.82
    return None, 0.0


def _dominant_type(types: list[CellDataType]) -> CellDataType:
    non_empty: list[CellDataType] = [value for value in types if value is not CellDataType.EMPTY]
    if not non_empty:
        return CellDataType.EMPTY

    counts: Counter[CellDataType] = Counter(non_empty)
    return counts.most_common(1)[0][0]


def _type_confidence(
    types: list[CellDataType],
    dominant: CellDataType,
) -> float:
    non_empty: list[CellDataType] = [value for value in types if value is not CellDataType.EMPTY]
    if not non_empty:
        return 1.0

    counts: Counter[CellDataType] = Counter(non_empty)
    return counts[dominant] / len(non_empty)


def _infer_cell_type(value: str | None) -> CellDataType:
    if value is None or not value.strip():
        return CellDataType.EMPTY
    text = value.strip()
    lowered = text.lower()
    if re.fullmatch(r"p\s*[<=>]\s*0?\.\d+", lowered):
        return CellDataType.P_VALUE
    if re.search(r"\b\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?\b", text) and (
        "ci" in lowered or "%" in lowered
    ):
        return CellDataType.CONFIDENCE_INTERVAL
    if re.fullmatch(r"[-+]?\d+(?:\.\d+)?\s*%", text):
        return CellDataType.PERCENTAGE
    if re.fullmatch(r"(?:19|20)\d{2}", text):
        return CellDataType.YEAR
    if re.fullmatch(r"[-+]?\d+", text.replace(",", "")):
        return CellDataType.INTEGER
    if re.fullmatch(r"[-+]?(?:\d+\.\d+|\d+,\d+)", text):
        return CellDataType.DECIMAL
    if re.search(r"\b(?:or|rr|hr|md|smd)\b", lowered) and re.search(r"\d", text):
        return CellDataType.EFFECT_ESTIMATE
    return CellDataType.TEXT
