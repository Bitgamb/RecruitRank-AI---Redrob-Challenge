from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, File, UploadFile

from ..config import settings
from ..schemas import JDParseResponse
from ..ranking.jd_parser import parse_jd

router = APIRouter(prefix="/api/jd", tags=["job-description"])


@router.get("/parse", response_model=JDParseResponse)
def parse_existing_jd() -> dict:
    return parse_jd(settings.jd_path)


@router.post("/parse", response_model=JDParseResponse)
async def parse_uploaded_jd(file: UploadFile | None = File(default=None)) -> dict:
    if file is None:
        return parse_jd(settings.jd_path)
    suffix = Path(file.filename or "jd.txt").suffix or ".txt"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)
    try:
        return parse_jd(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)

