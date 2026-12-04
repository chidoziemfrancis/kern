"""Regenerate the terminal screenshots in docs/screenshots/.

    python scripts/screenshots.py            # all screenshots
    python scripts/screenshots.py parser     # only names containing "parser"
"""

import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from miniml.cli import backend_ready  # noqa: E402

OUT = ROOT / "docs" / "screenshots"

FONTS = [
    "/System/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "C:/Windows/Fonts/consola.ttf",
]
SIZE, LINE, PAD, BAR, MIN_WIDTH = 26, 1.45, 36, 52, 1000
BG, BAR_BG, TEXT, DIM = "#0d1117", "#161b22", "#e6edf3", "#8b949e"
PROMPT, ERROR, WARNING = "#3fb950", "#ff7b72", "#d29922"
DOTS = ["#ff5f57", "#febc2e", "#28c840"]

BAD_CHARACTER = "START\nSPLIT 0.2 % 3\nEND\n"


@dataclass
class Shot:
    name: str
    title: str
    commands: list[str]
    files: dict[str, str] = field(default_factory=dict)
    backend: bool = False


SHOTS = [
    Shot("2026-12-04-source-program", "MiniML source program",
         ["cat examples/valid_decision_tree.mml"]),
    Shot("2026-12-04-lexer-tokens", "Lexical analysis: token output",
         ["python -m miniml examples/valid_decision_tree.mml --stage tokens"]),
    Shot("2026-12-04-lexer-error", "Lexical analysis: invalid character",
         ["cat bad.mml", "python -m miniml bad.mml --stage tokens"],
         files={"bad.mml": BAD_CHARACTER}),
    Shot("2026-12-04-parser-ast", "Syntax analysis: abstract syntax tree",
         ["python -m miniml examples/valid_decision_tree.mml --stage ast"]),
    Shot("2026-12-04-parser-error", "Syntax analysis: missing START",
         ["python -m miniml examples/err_missing_start.mml"]),
    Shot("2026-12-04-symbol-table", "Semantic analysis: symbol table",
         ["python -m miniml examples/valid_decision_tree.mml --stage symbols"]),
    Shot("2026-12-04-semantic-undeclared-target", "Semantic analysis: undeclared target",
         ["python -m miniml examples/err_undeclared_target.mml"]),
    Shot("2026-12-04-semantic-unsupported-model", "Semantic analysis: unsupported model",
         ["python -m miniml examples/err_unsupported_model.mml"]),
    Shot("2026-12-04-semantic-missing-csv", "Semantic analysis: dataset not found",
         ["python -m miniml examples/err_missing_csv.mml --stage symbols"]),
    Shot("tests", "Test suite",
         ["python -m pytest"]),
    Shot("backend-ir", "Intermediate code generation",
         ["python -m miniml examples/valid_decision_tree.mml --stage ir"], backend=True),
    Shot("backend-optimized-ir", "Code optimization",
         ["python -m miniml examples/valid_decision_tree.mml --stage opt"], backend=True),
    Shot("backend-python", "Python code generation",
         ["python -m miniml examples/valid_decision_tree.mml --stage py"], backend=True),
    Shot("backend-run", "Program execution",
         ["python -m miniml examples/valid_decision_tree.mml --run"], backend=True),
    Shot("backend-runtime-error", "Runtime error: CSV file missing",
         ["python -m miniml examples/err_missing_csv.mml --run"], backend=True),
]


def run(command: str, cwd: Path) -> list[tuple[str, str]]:
    argv = command.split()
    if argv[0] == "python":
        argv[0] = sys.executable
    env = {**os.environ, "PYTHONPATH": str(ROOT), "NO_COLOR": "1", "COLUMNS": "100",
           "PYTHONUNBUFFERED": "1"}
    result = subprocess.run(argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    lines, in_error = [], False
    for line in result.stdout.rstrip("\n").splitlines():
        if " error" in line.split(":")[0] or line.startswith("error:"):
            in_error = True
        elif not line.lstrip().split("|")[0].strip().isdigit() and not line.strip().startswith("|"):
            in_error = False
        lines.append(("err" if in_error else "out", line))
    return lines


def colour(kind: str, text: str) -> str:
    if kind == "prompt":
        return TEXT
    if text.startswith("warning:") or text.strip() == "Warnings:" or text.lstrip().startswith("line "):
        return WARNING
    if kind == "err" or " error" in text.split(":")[0]:
        return ERROR
    return TEXT


def render(title: str, lines: list[tuple[str, str]], path: Path) -> None:
    font = ImageFont.truetype(next(f for f in FONTS if Path(f).exists()), SIZE)
    char_w = font.getlength("M")
    line_h = int(SIZE * LINE)
    texts = [t.expandtabs(4) for _, t in lines]
    width = max(MIN_WIDTH, int(max(len(t) for t in texts) * char_w) + 2 * PAD + 20)
    height = BAR + 2 * PAD + line_h * len(lines)

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, BAR], fill=BAR_BG)
    for i, dot in enumerate(DOTS):
        x = 26 + i * 28
        draw.ellipse([x, BAR / 2 - 8, x + 16, BAR / 2 + 8], fill=dot)
    draw.text((width / 2, BAR / 2), title, font=font, fill=DIM, anchor="mm")

    y = BAR + PAD
    for (kind, _), text in zip(lines, texts):
        if kind == "prompt":
            draw.text((PAD, y), "$", font=font, fill=PROMPT)
            draw.text((PAD + 2 * char_w, y), text, font=font, fill=TEXT)
        else:
            draw.text((PAD, y), text, font=font, fill=colour(kind, text))
        y += line_h
    img.save(path)


def main(filters: list[str]) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    have_backend = backend_ready()
    for shot in SHOTS:
        if filters and not any(f in shot.name for f in filters):
            continue
        if shot.backend and not have_backend:
            print(f"skip   {shot.name} (backend not written yet)")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            cwd = ROOT
            if shot.files:
                cwd = Path(tmp)
                for name, content in shot.files.items():
                    (cwd / name).write_text(content)
            lines: list[tuple[str, str]] = []
            for i, command in enumerate(shot.commands):
                if i:
                    lines.append(("out", ""))
                lines.append(("prompt", command))
                lines += run(command, cwd)
        path = OUT / f"{shot.name}.png"
        render(shot.title, lines, path)
        print(f"wrote  {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
