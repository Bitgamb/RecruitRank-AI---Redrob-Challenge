from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import settings  # noqa: E402
from app.ranking.validator_runner import run_validator  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate generated submission CSV.")
    parser.add_argument("csv", type=Path, nargs="?", default=settings.submission_csv_path)
    args = parser.parse_args()
    result = run_validator(args.csv)
    print(result["output"])
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()

