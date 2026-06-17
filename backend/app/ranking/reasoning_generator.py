from __future__ import annotations

from typing import Any

from .text_builder import top_skills


def _candidate_skills(candidate: dict[str, Any], wanted: tuple[str, ...]) -> list[str]:
    matches: list[str] = []
    for skill in candidate.get("skills", []):
        name = str(skill.get("name", ""))
        lower = name.lower()
        if any(term in lower for term in wanted) and name not in matches:
            matches.append(name)
    return matches[:4]


def generate_reasoning(candidate: dict[str, Any], breakdown: dict[str, Any]) -> str:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    title = profile.get("current_title", "Candidate")
    years = float(profile.get("years_of_experience") or 0)
    location = profile.get("location", "")
    retrieval_skills = _candidate_skills(
        candidate,
        ("retrieval", "search", "vector", "faiss", "pinecone", "weaviate", "qdrant", "milvus", "elastic", "ranking", "recommend"),
    )
    ai_skills = _candidate_skills(
        candidate,
        ("python", "machine", "ml", "nlp", "embedding", "llm", "feature", "pytorch", "tensorflow"),
    )
    named_skills = retrieval_skills or ai_skills or top_skills(candidate, 3)
    skill_text = ", ".join(named_skills[:3]) if named_skills else "relevant engineering skills"
    behavior_bits = []
    if signals.get("open_to_work_flag"):
        behavior_bits.append("open to work")
    response = float(signals.get("recruiter_response_rate") or 0)
    if response:
        behavior_bits.append(f"{response:.0%} recruiter response rate")
    notice = int(signals.get("notice_period_days") or 0)
    if notice <= 30:
        behavior_bits.append("short notice period")
    elif notice >= 90:
        behavior_bits.append(f"{notice}-day notice period concern")
    if signals.get("willing_to_relocate"):
        behavior_bits.append("willing to relocate")

    strengths = []
    features = breakdown.get("features", {})
    if features.get("production_retrieval_score", 0) >= 0.7:
        strengths.append("strong production retrieval/search evidence")
    elif features.get("technical_depth_score", 0) >= 0.65:
        strengths.append("solid applied ML engineering signal")
    if features.get("evaluation_score", 0) >= 0.55:
        strengths.append("ranking/evaluation metric exposure")
    if features.get("product_startup_fit_score", 0) >= 0.65:
        strengths.append("product-company or scrappy shipping fit")
    if not strengths:
        strengths.append("adjacent profile with some matching signals")

    concern = ""
    risk_reasons = breakdown.get("risk", {}).get("reasons", [])
    if risk_reasons and breakdown.get("rank", 0) > 20:
        concern = f" Main concern: {risk_reasons[0]}."

    behavior_text = "; ".join(behavior_bits[:3]) if behavior_bits else "limited availability signal"
    return (
        f"{title} with {years:.1f} years in {location}; evidence includes {skill_text} and "
        f"{', '.join(strengths[:2])}. Behavioral signal: {behavior_text}.{concern}"
    )

