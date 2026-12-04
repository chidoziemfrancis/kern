"""Runner (backend, phase 5).

Writes generated Python to a file and runs it. The generated script is run
with the current working directory, so relative CSV paths such as
``data/students.csv`` resolve exactly as they did during compilation.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from miniml.errors import MiniMLRuntimeError


def write_program(code: str, path: Path) -> Path:
    """Write ``code`` to ``path``, creating parent folders as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")
    return path


def run_program(path: Path) -> int:
    """Run a generated script and return its exit code.

    Stdout is relayed to this process's stdout so callers (and the test
    harness) see the program's output. A non-zero exit raises
    ``MiniMLRuntimeError`` with a short summary instead of a traceback.
    """
    completed = subprocess.run(
        [sys.executable, str(path)],
        capture_output=True,
        text=True,
    )

    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr and completed.returncode == 0:
        print(completed.stderr, end="", file=sys.stderr)

    if completed.returncode != 0:
        raise MiniMLRuntimeError(_last_line(completed.stderr))

    return completed.returncode


def _last_line(stderr: str) -> str:
    """Return the final non-empty line of a traceback as a short message."""
    for line in reversed(stderr.splitlines()):
        if line.strip():
            return line.strip()
    return "generated program failed"
