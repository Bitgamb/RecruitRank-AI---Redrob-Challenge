from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from ..config import settings


def run_validator(csv_path: Path | None = None) -> dict[str, Any]:
    path = csv_path or settings.submission_csv_path
    validator = settings.validator_path
    if not validator.exists():
        return {"ok": False, "returncode": 1, "output": f"Validator not found: {validator}"}
    completed = subprocess.run(
        [sys.executable, str(validator), str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    output = "\n".join(part for part in [completed.stdout.strip(), completed.stderr.strip()] if part)
    return {"ok": completed.returncode == 0, "returncode": completed.returncode, "output": output}

