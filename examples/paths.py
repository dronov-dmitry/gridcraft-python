"""Output directory resolution for the example scripts."""

from __future__ import annotations

import os
from pathlib import Path


def output_dir() -> Path:
    """Return and create the directory where example outputs are written."""
    configured = os.environ.get("GRIDCRAFT_PYTHON_OUTPUT_DIR")
    directory = (
        Path(configured).expanduser() if configured else Path.cwd()
    )
    directory.mkdir(parents=True, exist_ok=True)
    return directory
