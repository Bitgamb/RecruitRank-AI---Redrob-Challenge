from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any


WEIGHTED_TERMS: dict[str, float] = {
    "embedding": 1.2,
    "embeddings": 1.2,
    "retrieval": 1.35,
    "search": 1.05,
    "vector": 1.2,
    "faiss": 1.35,
    "pinecone": 1.25,
    "weaviate": 1.25,
    "qdrant": 1.25,
    "milvus": 1.25,
    "elasticsearch": 1.15,
    "opensearch": 1.15,
    "ranking": 1.25,
    "ranker": 1.15,
    "recommendation": 1.15,
    "recommender": 1.15,
    "hybrid": 0.95,
    "semantic": 0.95,
    "nlp": 0.95,
    "python": 0.95,
    "production": 1.1,
    "deployed": 1.05,
    "shipped": 1.05,
    "users": 0.75,
    "ndcg": 1.25,
    "mrr": 1.2,
    "map": 1.0,
    "evaluation": 1.05,
    "a/b": 1.05,
    "ab": 0.85,
    "llm": 0.55,
    "rag": 0.7,
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#./-]+", text.lower())


def weighted_keyword_score(text: str, extra_terms: dict[str, float] | None = None) -> float:
    lower = text.lower()
    weights = dict(WEIGHTED_TERMS)
    if extra_terms:
        weights.update(extra_terms)
    total_weight = sum(weights.values())
    hit_weight = 0.0
    for term, weight in weights.items():
        if term in lower:
            # Repeated evidence helps, but with a cap to resist keyword stuffing.
            count = min(lower.count(term), 4)
            hit_weight += weight * (1 + math.log(count))
    return min(1.0, hit_weight / (total_weight * 0.42))


def career_evidence_score(candidate: dict[str, Any], terms: tuple[str, ...]) -> float:
    career_text = " ".join(
        f"{job.get('title', '')} {job.get('description', '')}"
        for job in candidate.get("career_history", [])
    ).lower()
    if not career_text:
        return 0.0
    hits = sum(1 for term in terms if term in career_text)
    return min(1.0, hits / max(3, len(terms) * 0.28))


def simple_cosine_score(query: str, document: str) -> float:
    query_counts = Counter(tokenize(query))
    doc_counts = Counter(tokenize(document))
    if not query_counts or not doc_counts:
        return 0.0
    numerator = sum(query_counts[token] * doc_counts.get(token, 0) for token in query_counts)
    query_norm = math.sqrt(sum(value * value for value in query_counts.values()))
    doc_norm = math.sqrt(sum(value * value for value in doc_counts.values()))
    if not query_norm or not doc_norm:
        return 0.0
    return numerator / (query_norm * doc_norm)


def semantic_match_score(jd: dict[str, Any], document: str, candidate: dict[str, Any]) -> float:
    structured = jd.get("structured", {})
    query = structured.get("query_text", "")
    lexical = weighted_keyword_score(document)
    cosine = simple_cosine_score(query, document)
    career = career_evidence_score(
        candidate,
        (
            "retrieval",
            "search",
            "ranking",
            "recommend",
            "embedding",
            "vector",
            "production",
            "deployed",
            "shipped",
            "evaluation",
        ),
    )
    return max(0.0, min(1.0, 0.55 * lexical + 0.2 * min(1.0, cosine * 8) + 0.25 * career))

