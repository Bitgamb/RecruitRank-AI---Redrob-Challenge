from __future__ import annotations

from datetime import date, datetime
from typing import Any

from ..config import settings


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _recency_score(last_active: str | None) -> tuple[float, int | None]:
    as_of = datetime.strptime(settings.as_of_date, "%Y-%m-%d").date()
    parsed = _parse_date(last_active)
    if not parsed:
        return 0.15, None
    days = max(0, (as_of - parsed).days)
    if days <= 14:
        return 1.0, days
    if days <= 30:
        return 0.9, days
    if days <= 60:
        return 0.75, days
    if days <= 120:
        return 0.45, days
    if days <= 180:
        return 0.25, days
    return 0.1, days


def score_behavior(candidate: dict[str, Any]) -> dict[str, Any]:
    signals = candidate.get("redrob_signals", {})
    recency, inactive_days = _recency_score(signals.get("last_active_date"))
    response_rate = float(signals.get("recruiter_response_rate") or 0)
    response_time = float(signals.get("avg_response_time_hours") or 240)
    notice = int(signals.get("notice_period_days") or 180)
    github = float(signals.get("github_activity_score") if signals.get("github_activity_score") is not None else -1)
    offer = float(signals.get("offer_acceptance_rate") if signals.get("offer_acceptance_rate") is not None else -1)

    components = {
        "open_to_work": 1.0 if signals.get("open_to_work_flag") else 0.35,
        "recency": recency,
        "recruiter_response": _clamp(response_rate),
        "response_speed": _clamp(1 - response_time / 240),
        "profile_completeness": _clamp(float(signals.get("profile_completeness_score") or 0) / 100),
        "notice_period": 1.0 if notice <= 30 else 0.78 if notice <= 60 else 0.46 if notice <= 90 else 0.18,
        "relocation_work_mode": 1.0
        if signals.get("willing_to_relocate") or signals.get("preferred_work_mode") in {"hybrid", "flexible"}
        else 0.55,
        "github_activity": 0.35 if github < 0 else _clamp(github / 100),
        "market_interest": _clamp(
            0.6 * min(1, float(signals.get("saved_by_recruiters_30d") or 0) / 12)
            + 0.4 * min(1, float(signals.get("search_appearance_30d") or 0) / 250)
        ),
        "interview_reliability": _clamp(float(signals.get("interview_completion_rate") or 0)),
        "offer_acceptance": 0.55 if offer < 0 else _clamp(offer),
        "verified_contact": (
            (0.34 if signals.get("verified_email") else 0)
            + (0.33 if signals.get("verified_phone") else 0)
            + (0.33 if signals.get("linkedin_connected") else 0)
        ),
    }
    weights = {
        "open_to_work": 0.12,
        "recency": 0.14,
        "recruiter_response": 0.16,
        "response_speed": 0.08,
        "profile_completeness": 0.08,
        "notice_period": 0.12,
        "relocation_work_mode": 0.08,
        "github_activity": 0.06,
        "market_interest": 0.06,
        "interview_reliability": 0.05,
        "offer_acceptance": 0.03,
        "verified_contact": 0.02,
    }
    score = sum(components[key] * weights[key] for key in weights)
    reasons: list[str] = []
    if signals.get("open_to_work_flag"):
        reasons.append("open to work")
    if inactive_days is not None:
        reasons.append(f"last active {inactive_days} days ago")
    if response_rate >= 0.65:
        reasons.append(f"{response_rate:.0%} recruiter response rate")
    if notice <= 30:
        reasons.append("short notice period")
    elif notice >= 90:
        reasons.append(f"{notice}-day notice period")
    if signals.get("willing_to_relocate"):
        reasons.append("willing to relocate")
    return {
        "score": round(_clamp(score), 4),
        "components": components,
        "inactive_days": inactive_days,
        "reasons": reasons,
    }

