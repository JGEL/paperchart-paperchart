from io import BytesIO

import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

router = APIRouter(prefix="/csv", tags=["csv"])


@router.post("/preview")
async def preview_csv(file: UploadFile = File(...)) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")

    content = await file.read()

    try:
        dataframe = pd.read_csv(BytesIO(content))
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read CSV: {exc}",
        ) from exc

    return {
    "filename": file.filename,
    "rows": len(dataframe),
    "columns": list(dataframe.columns),
    "preview": dataframe.head(20).to_dict(orient="records"),
    "data": dataframe.to_dict(orient="records"),
}
