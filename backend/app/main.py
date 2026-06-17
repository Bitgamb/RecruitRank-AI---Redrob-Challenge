from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .routes import candidates, export, jd, ranking
from .schemas import HealthResponse


app = FastAPI(title=settings.project_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health", response_model=HealthResponse)
def health() -> dict:
    return {
        "status": "ok",
        "project": settings.project_name,
        "candidates_path": str(settings.candidates_path),
        "jd_path": str(settings.jd_path),
    }


app.include_router(jd.router)
app.include_router(candidates.router)
app.include_router(ranking.router)
app.include_router(export.router)

