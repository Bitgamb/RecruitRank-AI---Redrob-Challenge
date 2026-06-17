from __future__ import annotations

import gzip
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from ..config import settings
from .text_builder import summarize_candidate


def _open_text(path: Path):
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open("r", encoding="utf-8")


def iter_candidates(path: Path | None = None, limit: int | None = None) -> Iterable[dict[str, Any]]:
    candidate_path = path or settings.candidates_path
    with _open_text(candidate_path) as handle:
        for index, line in enumerate(handle):
            if limit is not None and index >= limit:
                break
            if line.strip():
                yield json.loads(line)


@lru_cache(maxsize=4)
def dataset_stats(path_string: str | None = None) -> dict[str, Any]:
    path = Path(path_string) if path_string else settings.candidates_path
    total = 0
    if path.exists():
        with _open_text(path) as handle:
            total = sum(1 for line in handle if line.strip())
    return {
        "candidates_path": str(path),
        "candidates_file_exists": path.exists(),
        "total_candidates": total,
        "file_size_mb": round(path.stat().st_size / (1024 * 1024), 2) if path.exists() else 0,
        "jd_loaded": settings.jd_path.exists(),
    }


def find_candidate(candidate_id: str, path: Path | None = None) -> dict[str, Any] | None:
    for candidate in iter_candidates(path=path):
        if candidate.get("candidate_id") == candidate_id:
            return candidate
    return None


def list_candidates(
    limit: int = 25,
    offset: int = 0,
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
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    scanned_matches = 0

    def contains(value: str, needle: str | None) -> bool:
        return not needle or needle.lower() in value.lower()

    for candidate in iter_candidates():
        profile = candidate.get("profile", {})
        signals = candidate.get("redrob_signals", {})
        skills = " ".join(s.get("name", "") for s in candidate.get("skills", []))
        years = float(profile.get("years_of_experience") or 0)

        if candidate_id and candidate_id.lower() not in candidate.get("candidate_id", "").lower():
            continue
        if not contains(str(profile.get("location", "")), location):
            continue
        if not contains(str(profile.get("country", "")), country):
            continue
        if not contains(str(profile.get("current_title", "")), current_title):
            continue
        if not contains(str(profile.get("current_industry", "")), current_industry):
            continue
        if skill and skill.lower() not in skills.lower():
            continue
        if open_to_work is not None and bool(signals.get("open_to_work_flag")) != open_to_work:
            continue
        if min_years is not None and years < min_years:
            continue
        if max_years is not None and years > max_years:
            continue
        if max_notice_days is not None and int(signals.get("notice_period_days") or 0) > max_notice_days:
            continue
        if min_response_rate is not None and float(signals.get("recruiter_response_rate") or 0) < min_response_rate:
            continue

        if scanned_matches >= offset and len(items) < limit:
            items.append(summarize_candidate(candidate))
        scanned_matches += 1
        if len(items) >= limit:
            break

    return {"total_scanned": scanned_matches, "returned": len(items), "items": items}

