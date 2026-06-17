from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..config import settings
from ..ranking.validator_runner import run_validator

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/csv")
def download_csv() -> FileResponse:
    path = settings.submission_csv_path
    if not path.exists():
        raise HTTPException(status_code=404, detail="Run ranking before downloading CSV")
    return FileResponse(path, media_type="text/csv", filename=path.name)


@router.get("/breakdown")
def download_breakdown() -> FileResponse:
    path = settings.breakdown_json_path
    if not path.exists():
        raise HTTPException(status_code=404, detail="Run ranking before downloading score breakdown")
    return FileResponse(path, media_type="application/json", filename=path.name)


@router.post("/validate")
def validate_csv() -> dict:
    return run_validator(settings.submission_csv_path)

