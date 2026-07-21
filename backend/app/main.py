from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.papers import router as papers_router
from app.api.tables import router as tables_router
from app.config import get_settings
from app.api.csv import router as csv_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Open-source API for extracting scientific results and generating reproducible charts."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(papers_router, prefix="/api/v1")
app.include_router(tables_router, prefix="/api/v1")
app.include_router(csv_router, prefix="/api/v1")

@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {"name": settings.app_name, "docs": "/docs"}
