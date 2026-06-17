from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from ..db import get_candidate_explanation, get_latest_run
from ..schemas import RankingRunResponse
from ..ranking.final_ranker import RankingPipeline
from ..ranking.text_builder import summarize_candidate

router = APIRouter(prefix="/api/ranking", tags=["ranking"])


def _public_run(run: dict) -> dict:
    rows = []
    for row in run.get("rows", []):
        summary = row.get("summary")
        if summary is None and row.get("candidate"):
            summary = summarize_candidate(row["candidate"], row["score"], row["reasoning"])
        rows.append(
            {
                "rank": row["rank"],
                "candidate_id": row["candidate_id"],
                "score": row["score"],
                "raw_score": row["raw_score"],
                "reasoning": row["reasoning"],
                "summary": summary,
                "breakdown": row["breakdown"],
            }
        )
    return {**run, "rows": rows}


@router.post("/run", response_model=RankingRunResponse)
def run_ranking(limit: int | None = Query(default=None, ge=100, le=100000)) -> dict:
    run = RankingPipeline(limit=limit).run()
    return _public_run(run)


@router.get("/latest")
def latest_ranking() -> dict:
    latest = get_latest_run()
    if not latest:
        return {"rows": [], "validator": {"ok": False, "output": "No ranking run yet"}}
    return _public_run(latest)


@router.get("/{candidate_id}/explain")
def explain_candidate(candidate_id: str) -> dict:
    explanation = get_candidate_explanation(candidate_id)
    if not explanation:
        raise HTTPException(status_code=404, detail="Candidate not found in latest top 100")
    return explanation
