from __future__ import annotations

import heapq
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from ..config import settings
from ..db import save_ranking_run
from .behavioral_scorer import score_behavior
from .candidate_loader import iter_candidates
from .exporter import export_breakdown, export_submission
from .feature_extractor import extract_feature_scores
from .jd_parser import parse_jd
from .reasoning_generator import generate_reasoning
from .risk_penalty import compute_risk_penalty
from .semantic_ranker import semantic_match_score
from .text_builder import build_candidate_document, summarize_candidate
from .validator_runner import run_validator


ProgressCallback = Callable[[str, dict[str, Any]], None]


STAGES = [
    "Load candidates",
    "Parse JD",
    "Build candidate documents",
    "Compute semantic/text similarity",
    "Compute structured feature scores",
    "Apply behavioral multipliers",
    "Penalize risky/trap profiles",
    "Generate top 100 reasoning",
    "Export CSV",
    "Validate CSV",
]


def _emit(callback: ProgressCallback | None, stage: str, payload: dict[str, Any] | None = None) -> None:
    if callback:
        callback(stage, payload or {})


def _display_scores(sorted_rows: list[dict[str, Any]]) -> None:
    if not sorted_rows:
        return
    raw_values = [row["raw_score"] for row in sorted_rows[:100]]
    low = min(raw_values)
    high = max(raw_values)
    span = high - low or 1.0
    previous = 1.0000
    for row in sorted_rows[:100]:
        normalized = 0.2 + 0.799 * ((row["raw_score"] - low) / span)
        score = round(min(normalized, previous - 0.0001), 4)
        row["score"] = max(0.0001, score)
        previous = row["score"]


class RankingPipeline:
    def __init__(
        self,
        candidates_path: Path | None = None,
        jd_path: Path | None = None,
        pool_size: int | None = None,
        limit: int | None = None,
    ) -> None:
        self.candidates_path = candidates_path or settings.candidates_path
        self.jd_path = jd_path or settings.jd_path
        self.pool_size = pool_size or settings.candidate_pool_size
        self.limit = limit

    def _prefilter(self, jd: dict[str, Any], callback: ProgressCallback | None = None) -> tuple[list[tuple[float, str, int, dict[str, Any], str, float]], int]:
        heap: list[tuple[float, str, int, dict[str, Any], str, float]] = []
        total = 0
        _emit(callback, "Load candidates", {"path": str(self.candidates_path)})
        for index, candidate in enumerate(iter_candidates(self.candidates_path, self.limit)):
            total += 1
            document = build_candidate_document(candidate)
            semantic = semantic_match_score(jd, document, candidate)
            profile = candidate.get("profile", {})
            years = float(profile.get("years_of_experience") or 0)
            title = str(profile.get("current_title", "")).lower()
            title_bonus = 0.12 if any(word in title for word in ["ai", "ml", "machine", "data scientist", "engineer", "backend", "search"]) else 0.0
            exp_bonus = 0.1 if 5 <= years <= 9 else 0.04 if 4 <= years <= 11 else 0.0
            quick_score = semantic + title_bonus + exp_bonus
            entry = (quick_score, str(candidate.get("candidate_id", "")), index, candidate, document, semantic)
            if len(heap) < self.pool_size:
                heapq.heappush(heap, entry)
            elif entry[:3] > heap[0][:3]:
                heapq.heapreplace(heap, entry)
            if total % 10000 == 0:
                _emit(callback, "Compute semantic/text similarity", {"candidates_scanned": total})
        return heap, total

    def run(self, callback: ProgressCallback | None = None) -> dict[str, Any]:
        start = time.perf_counter()
        _emit(callback, "Parse JD", {"path": str(self.jd_path)})
        jd = parse_jd(self.jd_path)

        _emit(callback, "Build candidate documents", {})
        heap, total = self._prefilter(jd, callback)
        pool = sorted(heap, key=lambda item: (-item[0], item[1]))

        scored: list[dict[str, Any]] = []
        _emit(callback, "Compute structured feature scores", {"pool_size": len(pool)})
        for quick_score, candidate_id, _, candidate, document, semantic in pool:
            features = extract_feature_scores(candidate, document)
            _emit(callback, "Apply behavioral multipliers", {"candidate_id": candidate_id}) if len(scored) == 0 else None
            behavior = score_behavior(candidate)
            risk = compute_risk_penalty(candidate, document, features, behavior)
            base_score = (
                0.25 * semantic
                + 0.25 * features["technical_depth_score"]
                + 0.15 * features["production_retrieval_score"]
                + 0.10 * features["evaluation_score"]
                + 0.10 * features["product_startup_fit_score"]
                + 0.10 * behavior["score"]
                + 0.05 * features["location_logistics_score"]
            )
            raw_score = max(0.0, base_score * (1 - risk["penalty"]))
            breakdown = {
                "semantic_match_score": round(semantic, 4),
                "quick_prefilter_score": round(quick_score, 4),
                "features": {key: round(float(value), 4) for key, value in features.items()},
                "behavior": behavior,
                "risk": risk,
                "formula": {
                    "base_score": round(base_score, 4),
                    "risk_multiplier": round(1 - risk["penalty"], 4),
                    "raw_score": round(raw_score, 4),
                },
            }
            scored.append(
                {
                    "candidate_id": candidate_id,
                    "raw_score": raw_score,
                    "score": 0.0,
                    "candidate": candidate,
                    "summary": summarize_candidate(candidate),
                    "breakdown": breakdown,
                    "reasoning": "",
                }
            )

        _emit(callback, "Penalize risky/trap profiles", {"pool_size": len(scored)})
        scored.sort(key=lambda row: (-row["raw_score"], row["candidate_id"]))
        top_rows = scored[:100]
        _display_scores(top_rows)
        _emit(callback, "Generate top 100 reasoning", {})
        for rank, row in enumerate(top_rows, start=1):
            row["rank"] = rank
            row["breakdown"]["rank"] = rank
            row["reasoning"] = generate_reasoning(row["candidate"], row["breakdown"])
            row["summary"] = summarize_candidate(row["candidate"], row["score"], row["reasoning"])

        _emit(callback, "Export CSV", {"path": str(settings.submission_csv_path)})
        csv_path = export_submission(top_rows)

        elapsed = round(time.perf_counter() - start, 3)
        run = {
            "run_id": f"run_{uuid.uuid4().hex[:12]}",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "total_candidates": total,
            "elapsed_seconds": elapsed,
            "output_csv": str(csv_path),
            "breakdown_json": str(settings.breakdown_json_path),
            "validator": {"ok": False, "output": "Validator not run yet"},
            "top_score": top_rows[0]["score"] if top_rows else None,
            "summary": self._summary(top_rows, jd),
            "stages": STAGES,
        }
        breakdown_path = export_breakdown(top_rows, run)
        run["breakdown_json"] = str(breakdown_path)

        _emit(callback, "Validate CSV", {"path": str(csv_path)})
        run["validator"] = run_validator(csv_path)
        export_breakdown(top_rows, run, breakdown_path)
        save_ranking_run(run, top_rows)

        return {**run, "rows": top_rows}

    def _summary(self, rows: list[dict[str, Any]], jd: dict[str, Any]) -> dict[str, Any]:
        scores = [row["score"] for row in rows]
        locations = {}
        experiences = {"lt5": 0, "5to9": 0, "gt9": 0}
        behavior = {"open_to_work": 0, "relocation": 0, "fast_notice": 0}
        skill_counts = {"retrieval": 0, "evaluation": 0, "python": 0, "product": 0}
        for row in rows:
            candidate = row["candidate"]
            profile = candidate.get("profile", {})
            signals = candidate.get("redrob_signals", {})
            country = profile.get("country", "Unknown")
            locations[country] = locations.get(country, 0) + 1
            years = float(profile.get("years_of_experience") or 0)
            if years < 5:
                experiences["lt5"] += 1
            elif years <= 9:
                experiences["5to9"] += 1
            else:
                experiences["gt9"] += 1
            if signals.get("open_to_work_flag"):
                behavior["open_to_work"] += 1
            if signals.get("willing_to_relocate"):
                behavior["relocation"] += 1
            if int(signals.get("notice_period_days") or 0) <= 30:
                behavior["fast_notice"] += 1
            features = row["breakdown"]["features"]
            skill_counts["retrieval"] += int(features.get("search_retrieval_score", 0) >= 0.55)
            skill_counts["evaluation"] += int(features.get("evaluation_score", 0) >= 0.45)
            skill_counts["python"] += int(features.get("python_score", 0) >= 0.55)
            skill_counts["product"] += int(features.get("product_company_score", 0) >= 0.55)
        return {
            "jd": jd.get("structured", {}),
            "score_distribution": {
                "min": min(scores) if scores else None,
                "max": max(scores) if scores else None,
                "average": round(sum(scores) / len(scores), 4) if scores else None,
            },
            "experience_distribution": experiences,
            "behavioral_availability_distribution": behavior,
            "skill_match_distribution": skill_counts,
            "location_distribution": locations,
        }

