from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from ..config import settings


def export_submission(rows: list[dict[str, Any]], path: Path | None = None) -> Path:
    output_path = path or settings.submission_csv_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for row in rows[:100]:
            writer.writerow(
                [
                    row["candidate_id"],
                    row["rank"],
                    f"{float(row['score']):.4f}",
                    row["reasoning"],
                ]
            )
    return output_path


def export_breakdown(rows: list[dict[str, Any]], run: dict[str, Any], path: Path | None = None) -> Path:
    output_path = path or settings.breakdown_json_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"run": run, "rows": rows}
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    settings.latest_json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path

