from __future__ import annotations

from typing import Any

from .feature_extractor import AI_TERMS, ENGINEERING_TITLES, NON_ENGINEERING_TITLES, RETRIEVAL_TERMS, SERVICE_COMPANIES
from .semantic_ranker import career_evidence_score


def compute_risk_penalty(candidate: dict[str, Any], document: str, features: dict[str, Any], behavior: dict[str, Any]) -> dict[str, Any]:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    title = str(profile.get("current_title", "")).lower()
    summary = str(profile.get("summary", "")).lower()
    skills = candidate.get("skills", [])
    skill_names = " ".join(str(skill.get("name", "")) for skill in skills).lower()
    career_evidence = career_evidence_score(candidate, AI_TERMS + RETRIEVAL_TERMS)
    ai_skill_hits = sum(1 for term in AI_TERMS + RETRIEVAL_TERMS if term in skill_names)
    reasons: list[str] = []
    penalty = 0.0

    if ai_skill_hits >= 8 and career_evidence < 0.28:
        penalty += 0.18
        reasons.append("AI keyword-heavy skills with weak career evidence")

    if any(term in title for term in NON_ENGINEERING_TITLES) and career_evidence < 0.35:
        penalty += 0.2
        reasons.append("current title is not engineering-aligned")

    shallow_terms = ("chatgpt", "langchain", "wrapper", "tutorial", "side project", "openai api", "prompt")
    if any(term in summary for term in shallow_terms) and features.get("production_retrieval_score", 0) < 0.45:
        penalty += 0.14
        reasons.append("AI exposure looks shallow or wrapper-oriented")

    research_terms = ("academic", "research lab", "paper", "publication", "ph.d", "phd")
    if any(term in document.lower() for term in research_terms) and features.get("hands_on_coding_score", 0) < 0.45:
        penalty += 0.12
        reasons.append("research signal without enough production deployment")

    inactive_days = behavior.get("inactive_days")
    if inactive_days is not None and inactive_days > 150:
        penalty += 0.13
        reasons.append("inactive on Redrob")

    if float(signals.get("recruiter_response_rate") or 0) < 0.2:
        penalty += 0.1
        reasons.append("poor recruiter response rate")

    if int(signals.get("notice_period_days") or 0) > 90:
        penalty += 0.1
        reasons.append("long notice period")

    expert_zero_duration = sum(
        1
        for skill in skills
        if str(skill.get("proficiency", "")).lower() == "expert" and int(skill.get("duration_months") or 0) == 0
    )
    if len(skills) > 28 or expert_zero_duration >= 3:
        penalty += 0.12
        reasons.append("suspicious skill overload")

    companies = {str(job.get("company", "")).lower() for job in candidate.get("career_history", [])}
    companies.add(str(profile.get("current_company", "")).lower())
    service_only = bool(companies) and all(any(service in company for service in SERVICE_COMPANIES) for company in companies)
    if service_only and features.get("product_company_score", 0) < 0.45:
        penalty += 0.09
        reasons.append("services-only background")

    engineering_title = any(term in title for term in ENGINEERING_TITLES)
    if not engineering_title and features.get("hands_on_coding_score", 0) < 0.45:
        penalty += 0.08
        reasons.append("hands-on coding signal is weak for the title")

    return {"penalty": min(0.62, round(penalty, 4)), "reasons": reasons}

