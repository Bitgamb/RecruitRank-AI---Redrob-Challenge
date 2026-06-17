from __future__ import annotations

import argparse
import sys
import time
import tracemalloc
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.ranking.final_ranker import RankingPipeline  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile runtime and peak Python allocations.")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    tracemalloc.start()
    started = time.perf_counter()
    run = RankingPipeline(limit=args.limit).run()
    current, peak = tracemalloc.get_traced_memory()
    elapsed = time.perf_counter() - started
    print(f"Run: {run['run_id']}")
    print(f"Elapsed seconds: {elapsed:.3f}")
    print(f"Reported pipeline seconds: {run['elapsed_seconds']:.3f}")
    print(f"Current Python allocations MB: {current / 1024 / 1024:.2f}")
    print(f"Peak Python allocations MB: {peak / 1024 / 1024:.2f}")
    print(f"CSV: {run['output_csv']}")


if __name__ == "__main__":
    main()

