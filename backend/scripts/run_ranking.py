from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.ranking.final_ranker import RankingPipeline  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RecruitRank AI ranking pipeline.")
    parser.add_argument("--candidates", type=Path, default=None, help="Path to candidates.jsonl or .jsonl.gz")
    parser.add_argument("--jd", type=Path, default=None, help="Path to JD docx/txt/pdf")
    parser.add_argument("--pool-size", type=int, default=None, help="Candidate prefilter pool size")
    parser.add_argument("--limit", type=int, default=None, help="Optional candidate limit for smoke tests")
    args = parser.parse_args()

    def progress(stage: str, payload: dict) -> None:
        if payload.get("candidates_scanned") and payload["candidates_scanned"] % 50000 != 0:
            return
        print(f"[{stage}] {payload}")

    run = RankingPipeline(
        candidates_path=args.candidates,
        jd_path=args.jd,
        pool_size=args.pool_size,
        limit=args.limit,
    ).run(progress)
    print(f"Run: {run['run_id']}")
    print(f"Candidates scanned: {run['total_candidates']}")
    print(f"Elapsed seconds: {run['elapsed_seconds']}")
    print(f"CSV: {run['output_csv']}")
    print(f"Validator: {run['validator']['output']}")


if __name__ == "__main__":
    main()

