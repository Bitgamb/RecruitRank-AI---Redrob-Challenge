from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .config import settings


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or settings.db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ranking_runs (
                run_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                total_candidates INTEGER NOT NULL,
                elapsed_seconds REAL NOT NULL,
                output_csv TEXT NOT NULL,
                breakdown_json TEXT NOT NULL,
                validator_ok INTEGER NOT NULL,
                validator_output TEXT NOT NULL,
                top_score REAL,
                summary_json TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ranking_results (
                run_id TEXT NOT NULL,
                rank INTEGER NOT NULL,
                candidate_id TEXT NOT NULL,
                score REAL NOT NULL,
                raw_score REAL NOT NULL,
                reasoning TEXT NOT NULL,
                breakdown_json TEXT NOT NULL,
                candidate_json TEXT NOT NULL,
                PRIMARY KEY (run_id, rank)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_ranking_results_candidate ON ranking_results(candidate_id)"
        )


def save_ranking_run(run: dict[str, Any], rows: list[dict[str, Any]]) -> None:
    init_db()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO ranking_runs (
                run_id, created_at, total_candidates, elapsed_seconds, output_csv,
                breakdown_json, validator_ok, validator_output, top_score, summary_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run["run_id"],
                run["created_at"],
                run["total_candidates"],
                run["elapsed_seconds"],
                run["output_csv"],
                run["breakdown_json"],
                1 if run["validator"]["ok"] else 0,
                run["validator"].get("output", ""),
                run.get("top_score"),
                json.dumps(run.get("summary", {}), ensure_ascii=False),
            ),
        )
        conn.execute("DELETE FROM ranking_results WHERE run_id = ?", (run["run_id"],))
        conn.executemany(
            """
            INSERT INTO ranking_results (
                run_id, rank, candidate_id, score, raw_score, reasoning,
                breakdown_json, candidate_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    run["run_id"],
                    row["rank"],
                    row["candidate_id"],
                    row["score"],
                    row["raw_score"],
                    row["reasoning"],
                    json.dumps(row["breakdown"], ensure_ascii=False),
                    json.dumps(row["candidate"], ensure_ascii=False),
                )
                for row in rows
            ],
        )


def get_latest_run() -> dict[str, Any] | None:
    init_db()
    with get_connection() as conn:
        run = conn.execute(
            "SELECT * FROM ranking_runs ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        if not run:
            return get_latest_run_from_artifact()
        rows = conn.execute(
            "SELECT * FROM ranking_results WHERE run_id = ? ORDER BY rank ASC",
            (run["run_id"],),
        ).fetchall()
    return {
        "run_id": run["run_id"],
        "created_at": run["created_at"],
        "total_candidates": run["total_candidates"],
        "elapsed_seconds": run["elapsed_seconds"],
        "output_csv": run["output_csv"],
        "breakdown_json": run["breakdown_json"],
        "validator": {
            "ok": bool(run["validator_ok"]),
            "output": run["validator_output"],
        },
        "top_score": run["top_score"],
        "summary": json.loads(run["summary_json"]),
        "rows": [
            {
                "rank": row["rank"],
                "candidate_id": row["candidate_id"],
                "score": row["score"],
                "raw_score": row["raw_score"],
                "reasoning": row["reasoning"],
                "breakdown": json.loads(row["breakdown_json"]),
                "candidate": json.loads(row["candidate_json"]),
            }
            for row in rows
        ],
    }


def get_latest_run_from_artifact() -> dict[str, Any] | None:
    path = settings.breakdown_json_path
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        run = payload.get("run", {})
        rows = payload.get("rows", [])
        if not run or not rows:
            return None
        return {**run, "rows": rows}
    except (OSError, json.JSONDecodeError):
        return None


def get_candidate_explanation(candidate_id: str) -> dict[str, Any] | None:
    latest = get_latest_run()
    if not latest:
        return None
    for row in latest["rows"]:
        if row["candidate_id"] == candidate_id:
            return row
    return None
