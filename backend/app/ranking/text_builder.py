from __future__ import annotations

from typing import Any


def _join(values: list[str]) -> str:
    return " ".join(v for v in values if v)


def skill_names(candidate: dict[str, Any]) -> list[str]:
    return [str(skill.get("name", "")).strip() for skill in candidate.get("skills", []) if skill.get("name")]


def top_skills(candidate: dict[str, Any], limit: int = 8) -> list[str]:
    skills = sorted(
        candidate.get("skills", []),
        key=lambda item: (
            int(item.get("endorsements") or 0),
            int(item.get("duration_months") or 0),
        ),
        reverse=True,
    )
    return [str(skill.get("name", "")).strip() for skill in skills[:limit] if skill.get("name")]


def build_candidate_document(candidate: dict[str, Any]) -> str:
    profile = candidate.get("profile", {})
    career = candidate.get("career_history", [])
    education = candidate.get("education", [])
    certifications = candidate.get("certifications", [])
    signals = candidate.get("redrob_signals", {})

    career_text = []
    for job in career:
        career_text.append(
            _join(
                [
                    str(job.get("title", "")),
                    str(job.get("industry", "")),
                    str(job.get("company_size", "")),
                    str(job.get("description", "")),
                ]
            )
        )
    education_text = [
        _join(
            [
                str(item.get("degree", "")),
                str(item.get("field_of_study", "")),
                str(item.get("institution", "")),
                str(item.get("tier", "")),
            ]
        )
        for item in education
    ]
    cert_text = [
        _join([str(item.get("name", "")), str(item.get("issuer", ""))])
        for item in certifications
    ]
    skills_text = " ".join(
        f"{skill.get('name', '')} {skill.get('proficiency', '')} {skill.get('duration_months', '')} months"
        for skill in candidate.get("skills", [])
    )
    behavioral_text = _join(
        [
            "open to work" if signals.get("open_to_work_flag") else "",
            "willing relocate" if signals.get("willing_to_relocate") else "",
            str(signals.get("preferred_work_mode", "")),
        ]
    )
    return _join(
        [
            str(profile.get("headline", "")),
            str(profile.get("summary", "")),
            str(profile.get("current_title", "")),
            str(profile.get("current_industry", "")),
            str(profile.get("location", "")),
            str(profile.get("country", "")),
            " ".join(career_text),
            skills_text,
            " ".join(education_text),
            " ".join(cert_text),
            behavioral_text,
        ]
    )


def summarize_candidate(candidate: dict[str, Any], score: float | None = None, reasoning: str | None = None) -> dict[str, Any]:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    return {
        "candidate_id": candidate.get("candidate_id", ""),
        "headline": profile.get("headline", ""),
        "current_title": profile.get("current_title", ""),
        "current_industry": profile.get("current_industry", ""),
        "years_of_experience": float(profile.get("years_of_experience") or 0),
        "location": profile.get("location", ""),
        "country": profile.get("country", ""),
        "open_to_work": bool(signals.get("open_to_work_flag")),
        "notice_period_days": int(signals.get("notice_period_days") or 0),
        "recruiter_response_rate": float(signals.get("recruiter_response_rate") or 0),
        "top_skills": top_skills(candidate, 8),
        "score": score,
        "reasoning": reasoning,
    }

