from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from ..db import get_latest_run
from ..schemas import CandidateListResponse, DatasetStatsResponse
from ..ranking.candidate_loader import dataset_stats, find_candidate, list_candidates

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.get("/stats", response_model=DatasetStatsResponse)
def stats() -> dict:
    latest = get_latest_run()
    latest_payload = None
    if latest:
        latest_payload = {
            "run_id": latest["run_id"],
            "created_at": latest["created_at"],
            "top_score": latest["top_score"],
            "validator_ok": latest["validator"]["ok"],
            "elapsed_seconds": latest["elapsed_seconds"],
        }
    return {**dataset_stats(), "latest_run": latest_payload}


@router.get("", response_model=CandidateListResponse)
def candidates(
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    candidate_id: str | None = None,
    location: str | None = None,
    country: str | None = None,
    current_title: str | None = None,
    current_industry: str | None = None,
    skill: str | None = None,
    open_to_work: bool | None = None,
    min_years: float | None = None,
    max_years: float | None = None,
    max_notice_days: int | None = None,
    min_response_rate: float | None = None,
) -> dict:
    return list_candidates(
        limit=limit,
        offset=offset,
        candidate_id=candidate_id,
        location=location,
        country=country,
        current_title=current_title,
        current_industry=current_industry,
        skill=skill,
        open_to_work=open_to_work,
        min_years=min_years,
        max_years=max_years,
        max_notice_days=max_notice_days,
        min_response_rate=min_response_rate,
    )


@router.get("/{candidate_id}")
def candidate_detail(candidate_id: str) -> dict:
    candidate = find_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate

