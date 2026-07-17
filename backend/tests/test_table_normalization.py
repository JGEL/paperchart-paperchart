from app.normalization.tables import (
    CellDataType,
    TableFunction,
    analyse_table,
    analysis_to_dict,
)


def test_classifies_systematic_review_characteristics_table() -> None:
    cells = [
        ["Author, year", "Country", "Study design", "Participants", "Key findings"],
        ["Smith, 2021", "Spain", "Cohort", "120", "Higher exposure was associated"],
        ["Lee, 2023", "Korea", "Cross-sectional", "87", "No clear association"],
    ]

    result = analyse_table(cells)

    assert result.table_function == TableFunction.STUDY_CHARACTERISTICS
    assert result.header_row_count == 1
    assert result.columns[0].semantic_role == "study_identifier"
    assert result.columns[3].semantic_role == "population"
    assert result.columns[3].data_type == CellDataType.INTEGER
    assert result.columns[4].semantic_role == "key_findings"


def test_handles_multilevel_headers_without_losing_original_cells() -> None:
    cells = [
        ["Study", "Adjusted effect", "Adjusted effect", "Risk of bias"],
        ["Author", "OR", "95% CI", "Overall"],
        ["Doe 2020", "1.42", "1.10-1.85", "Low"],
    ]

    result = analyse_table(cells)
    payload = analysis_to_dict(result)

    assert result.header_row_count == 2
    assert result.table_function == TableFunction.EFFECT_ESTIMATES
    assert result.columns[1].original_header == "Adjusted effect | OR"
    assert result.columns[2].data_type == CellDataType.CONFIDENCE_INTERVAL
    assert payload["columns"][3]["semantic_role"] == "risk_of_bias"


def test_unknown_columns_remain_unassigned() -> None:
    result = analyse_table(
        [
            ["Local coding label", "Contextual notes"],
            ["A7", "Discussed during synthesis meeting"],
        ]
    )

    assert result.columns[0].semantic_role is None
    assert result.columns[1].semantic_role is None
    assert result.columns[1].data_type == CellDataType.TEXT
