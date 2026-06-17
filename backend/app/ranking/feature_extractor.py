from __future__ import annotations

from typing import Any

from .semantic_ranker import career_evidence_score


AI_TERMS = (
    "machine learning",
    "ml",
    "ai",
    "artificial intelligence",
    "nlp",
    "llm",
    "transformer",
    "bert",
    "embedding",
    "fine-tuning",
    "rag",
    "model",
    "feature engineering",
)
RETRIEVAL_TERMS = (
    "retrieval",
    "vector",
    "faiss",
    "pinecone",
    "weaviate",
    "qdrant",
    "milvus",
    "elasticsearch",
    "opensearch",
    "search",
    "ranking",
    "ranker",
    "recommendation",
    "recommender",
    "hybrid",
)
EVAL_TERMS = (
    "ndcg",
    "mrr",
    "map",
    "precision@",
    "recall@",
    "offline evaluation",
    "a/b",
    "ab test",
    "ranking metrics",
    "evaluation framework",
)
PYTHON_TERMS = ("python", "pandas", "numpy", "scikit", "sklearn", "fastapi", "flask", "pytorch", "tensorflow")
PRODUCTION_TERMS = (
    "production",
    "deployed",
    "shipped",
    "real users",
    "scale",
    "latency",
    "monitoring",
    "on-call",
    "pipeline",
    "service",
    "api",
    "inference",
)
PRODUCT_INDUSTRIES = {
    "software",
    "fintech",
    "e-commerce",
    "internet",
    "saas",
    "hr tech",
    "edtech",
    "healthtech",
    "ai/ml",
    "marketplace",
}
SERVICE_COMPANIES = {"tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini", "mindtree", "ltimindtree"}
NON_ENGINEERING_TITLES = (
    "marketing",
    "sales",
    "hr",
    "operations",
    "accountant",
    "customer support",
    "content",
    "graphic",
    "civil",
    "mechanical",
)
ENGINEERING_TITLES = (
    "engineer",
    "developer",
    "scientist",
    "architect",
    "machine learning",
    "ml",
    "ai",
    "backend",
    "data",
    "search",
)


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _term_score(text: str, terms: tuple[str, ...], divisor: float = 4.0) -> float:
    lower = text.lower()
    hits = sum(1 for term in terms if term in lower)
    return clamp(hits / divisor)


def _skill_score(candidate: dict[str, Any], terms: tuple[str, ...], divisor: float = 5.0) -> float:
    skills = " ".join(str(skill.get("name", "")) for skill in candidate.get("skills", [])).lower()
    hits = sum(1 for term in terms if term in skills)
    return clamp(hits / divisor)


def _experience_fit(years: float) -> float:
    if 5 <= years <= 9:
        return 1.0
    if 4 <= years < 5 or 9 < years <= 11:
        return 0.82
    if 3 <= years < 4 or 11 < years <= 13:
        return 0.58
    if years < 3:
        return clamp(years / 5)
    return 0.42


def _location_fit(candidate: dict[str, Any]) -> float:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    location = f"{profile.get('location', '')} {profile.get('country', '')}".lower()
    if any(city in location for city in ["pune", "noida", "delhi", "ncr", "gurgaon", "gurugram"]):
        return 1.0
    if any(city in location for city in ["hyderabad", "mumbai", "bangalore", "bengaluru", "chennai", "india"]):
        return 0.86
    if signals.get("willing_to_relocate"):
        return 0.8
    if profile.get("country", "").lower() == "india":
        return 0.7
    return 0.32


def _career_stability(candidate: dict[str, Any]) -> float:
    history = candidate.get("career_history", [])
    if not history:
        return 0.4
    durations = [int(job.get("duration_months") or 0) for job in history]
    avg_months = sum(durations) / max(1, len(durations))
    short_roles = sum(1 for months in durations if months and months < 18)
    title_jumps = max(0, len(history) - 4)
    return clamp(0.45 + min(avg_months, 48) / 96 - short_roles * 0.08 - title_jumps * 0.06)


def _product_company_score(candidate: dict[str, Any], text: str) -> float:
    profile = candidate.get("profile", {})
    histories = candidate.get("career_history", [])
    industries = {str(profile.get("current_industry", "")).lower()}
    industries.update(str(job.get("industry", "")).lower() for job in histories)
    product_industry_hit = any(any(product in industry for product in PRODUCT_INDUSTRIES) for industry in industries)
    product_text_hit = _term_score(text, ("product", "users", "saas", "marketplace", "customer-facing", "recruiter"), 3)
    companies = {str(job.get("company", "")).lower() for job in histories}
    companies.add(str(profile.get("current_company", "")).lower())
    service_only = bool(companies) and all(any(service in company for service in SERVICE_COMPANIES) for company in companies)
    score = (0.55 if product_industry_hit else 0.25) + 0.45 * product_text_hit
    if service_only:
        score -= 0.22
    return clamp(score)


def _startup_scrappiness_score(candidate: dict[str, Any], text: str) -> float:
    profile = candidate.get("profile", {})
    company_size = str(profile.get("current_company_size", ""))
    small_company = 0.2 if company_size in {"1-10", "11-50", "51-200"} else 0.0
    ownership = _term_score(text, ("built from scratch", "owned", "ship", "shipped", "launched", "zero to one", "founding"), 4)
    product = _term_score(text, ("pm", "product", "user", "recruiter", "customer feedback", "iterate"), 4)
    return clamp(small_company + 0.45 * ownership + 0.35 * product + 0.2)


def _seniority_score(candidate: dict[str, Any], years: float) -> float:
    title = str(candidate.get("profile", {}).get("current_title", "")).lower()
    title_fit = 0.4
    if any(word in title for word in ["senior", "lead", "staff", "principal", "architect"]):
        title_fit = 1.0
    elif any(word in title for word in ENGINEERING_TITLES):
        title_fit = 0.78
    return clamp(0.55 * title_fit + 0.45 * _experience_fit(years))


def extract_feature_scores(candidate: dict[str, Any], document: str) -> dict[str, Any]:
    profile = candidate.get("profile", {})
    years = float(profile.get("years_of_experience") or 0)
    ai_career = career_evidence_score(candidate, AI_TERMS + PRODUCTION_TERMS)
    retrieval_career = career_evidence_score(candidate, RETRIEVAL_TERMS + PRODUCTION_TERMS)
    eval_career = career_evidence_score(candidate, EVAL_TERMS)

    ai_ml_depth = clamp(0.65 * ai_career + 0.25 * _skill_score(candidate, AI_TERMS, 5) + 0.1 * _term_score(document, PRODUCTION_TERMS, 4))
    search_retrieval = clamp(0.7 * retrieval_career + 0.2 * _skill_score(candidate, RETRIEVAL_TERMS, 5) + 0.1 * _term_score(document, RETRIEVAL_TERMS, 6))
    evaluation = clamp(0.75 * eval_career + 0.25 * _skill_score(candidate, EVAL_TERMS, 3))
    python = clamp(0.6 * _term_score(document, PYTHON_TERMS, 3) + 0.4 * _skill_score(candidate, PYTHON_TERMS, 2))
    product_company = _product_company_score(candidate, document)
    startup = _startup_scrappiness_score(candidate, document)
    stability = _career_stability(candidate)
    seniority = _seniority_score(candidate, years)
    hands_on = clamp(0.45 * python + 0.35 * _term_score(document, PRODUCTION_TERMS, 4) + 0.2 * _term_score(document, ("code", "coding", "api", "backend", "service", "microservice"), 4))
    domain = clamp(0.45 * search_retrieval + 0.25 * _term_score(document, ("hr", "recruit", "talent", "marketplace"), 3) + 0.3 * ai_ml_depth)

    technical_depth = clamp(
        0.3 * ai_ml_depth
        + 0.2 * python
        + 0.2 * hands_on
        + 0.15 * seniority
        + 0.15 * _term_score(document, PRODUCTION_TERMS, 4)
    )
    production_retrieval = clamp(0.65 * search_retrieval + 0.25 * _term_score(document, PRODUCTION_TERMS, 4) + 0.1 * domain)
    product_startup_fit = clamp(0.45 * product_company + 0.3 * startup + 0.15 * stability + 0.1 * seniority)
    location_logistics = _location_fit(candidate)

    return {
        "experience_fit_score": _experience_fit(years),
        "ai_ml_depth_score": ai_ml_depth,
        "search_retrieval_score": search_retrieval,
        "evaluation_score": evaluation,
        "python_score": python,
        "product_company_score": product_company,
        "startup_scrappiness_score": startup,
        "location_fit_score": location_logistics,
        "career_stability_score": stability,
        "seniority_fit_score": seniority,
        "hands_on_coding_score": hands_on,
        "domain_relevance_score": domain,
        "technical_depth_score": technical_depth,
        "production_retrieval_score": production_retrieval,
        "product_startup_fit_score": product_startup_fit,
        "location_logistics_score": location_logistics,
    }

