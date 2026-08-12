"""Serverless entrypoint. The repository root has to be importable before the
app package resolves, because the function runs from inside api/."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402

__all__ = ["app"]
