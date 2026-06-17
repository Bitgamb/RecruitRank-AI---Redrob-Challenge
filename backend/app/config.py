from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_ROOT.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent
CHALLENGE_DIR = (
    WORKSPACE_ROOT
    / "[PUB] India_runs_data_and_ai_challenge"
    / "India_runs_data_and_ai_challenge"
)


def _first_existing(candidates: list[Path]) -> Path:
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


@dataclass(frozen=True)
class Settings:
    project_name: str = "RecruitRank AI"
    team_id: str = os.getenv("RECRUITRANK_TEAM_ID", "team_xxx")
    as_of_date: str = os.getenv("RECRUITRANK_AS_OF_DATE", "2026-06-17")
    candidate_pool_size: int = int(os.getenv("RECRUITRANK_POOL_SIZE", "2000"))

    @property
    def data_dir(self) -> Path:
        return Path(os.getenv("RECRUITRANK_DATA_DIR", BACKEND_ROOT / "data"))

    @property
    def outputs_dir(self) -> Path:
        path = Path(os.getenv("RECRUITRANK_OUTPUT_DIR", BACKEND_ROOT / "outputs"))
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def db_path(self) -> Path:
        return Path(os.getenv("RECRUITRANK_DB_PATH", self.outputs_dir / "recruitrank.sqlite3"))

    @property
    def candidates_path(self) -> Path:
        env_path = os.getenv("RECRUITRANK_CANDIDATES_PATH")
        if env_path:
            return Path(env_path)
        return _first_existing(
            [
                self.data_dir / "candidates.jsonl",
                self.data_dir / "candidates.jsonl.gz",
                CHALLENGE_DIR / "candidates.jsonl",
                CHALLENGE_DIR / "candidates.jsonl.gz",
            ]
        )

    @property
    def sample_candidates_path(self) -> Path:
        return _first_existing(
            [
                self.data_dir / "sample_candidates.json",
                CHALLENGE_DIR / "sample_candidates.json",
            ]
        )

    @property
    def jd_path(self) -> Path:
        env_path = os.getenv("RECRUITRANK_JD_PATH")
        if env_path:
            return Path(env_path)
        return _first_existing(
            [
                self.data_dir / "job_description.docx",
                self.data_dir / "job_description.txt",
                CHALLENGE_DIR / "job_description.docx",
            ]
        )

    @property
    def validator_path(self) -> Path:
        env_path = os.getenv("RECRUITRANK_VALIDATOR_PATH")
        if env_path:
            return Path(env_path)
        return _first_existing(
            [
                self.data_dir / "validate_submission.py",
                CHALLENGE_DIR / "validate_submission.py",
            ]
        )

    @property
    def submission_csv_path(self) -> Path:
        return self.outputs_dir / f"{self.team_id}.csv"

    @property
    def breakdown_json_path(self) -> Path:
        return self.outputs_dir / "score_breakdown.json"

    @property
    def latest_json_path(self) -> Path:
        return self.outputs_dir / "latest_ranking.json"


settings = Settings()

