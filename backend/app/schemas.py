from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    project: str
    candidates_path: str
    jd_path: str


class CandidateSummary(BaseModel):
    candidate_id: str
    headline: str = ""
    current_title: str = ""
    current_industry: str = ""
    years_of_experience: float = 0
    location: str = ""
    country: str = ""
    open_to_work: bool = False
    notice_period_days: int = 0
    recruiter_response_rate: float = 0
    top_skills: list[str] = Field(default_factory=list)
    score: float | None = None
    reasoning: str | None = None


class CandidateListResponse(BaseModel):
    total_scanned: int
    returned: int
    items: list[CandidateSummary]


class DatasetStatsResponse(BaseModel):
    candidates_path: str
    candidates_file_exists: bool
    total_candidates: int
    file_size_mb: float
    jd_loaded: bool
    latest_run: dict[str, Any] | None = None


class JDParseResponse(BaseModel):
    source_path: str
    raw_text: str
    structured: dict[str, Any]


class RankingRunResponse(BaseModel):
    run_id: str
    created_at: str
    total_candidates: int
    elapsed_seconds: float
    output_csv: str
    breakdown_json: str
    validator: dict[str, Any]
    summary: dict[str, Any]
    rows: list[dict[str, Any]]

