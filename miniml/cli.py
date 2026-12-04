import argparse
import importlib
import sys
from pathlib import Path

from miniml.errors import CompilerError
from miniml.frontend.ast_printer import format_ast
from miniml.frontend.lexer import format_tokens, tokenize
from miniml.frontend.parser import parse
from miniml.frontend.semantic import analyze

STAGES = ("tokens", "ast", "symbols", "ir", "opt", "py")

BACKEND = {
    "ir": ("miniml.backend.ir_gen", "generate_ir"),        # (program, table) -> list[Instr]
    "opt": ("miniml.backend.optimizer", "optimize"),       # (ir) -> list[Instr]
    "py": ("miniml.backend.codegen", "generate_python"),   # (ir) -> str
    "write": ("miniml.backend.runner", "write_program"),   # (code, path) -> Path
    "run": ("miniml.backend.runner", "run_program"),       # (path) -> int
}


class StageUnavailable(Exception):
    pass


def backend(step: str):
    module, name = BACKEND[step]
    fn = getattr(importlib.import_module(module), name, None)
    if fn is None:
        raise StageUnavailable(f"{module}.{name}() has not been written yet")
    return fn


def backend_ready() -> bool:
    try:
        for step in BACKEND:
            backend(step)
        return True
    except StageUnavailable:
        return False


def format_ir(ir) -> str:
    return "\n".join(f"{i:>3}  {instr}" for i, instr in enumerate(ir))


def compile_source(source: str, stage: str | None = None,
                   base_dir: Path | None = None) -> tuple[str, list[str]]:
    tokens = tokenize(source)
    if stage == "tokens":
        return format_tokens(tokens), []

    program = parse(tokens)
    if stage == "ast":
        return format_ast(program), []

    table = analyze(program, base_dir)
    if stage == "symbols":
        return table.dump(), []

    ir = backend("ir")(program, table)
    if stage == "ir":
        return format_ir(ir), table.warnings

    ir = backend("opt")(ir)
    if stage == "opt":
        return format_ir(ir), table.warnings

    return backend("py")(ir), table.warnings


def format_error(error: CompilerError, source: str) -> str:
    text = str(error)
    lines = source.splitlines()
    if 1 <= error.line <= len(lines):
        code = lines[error.line - 1]
        gutter = f"{error.line:>4} | "
        pad = "".join(c if c == "\t" else " " for c in code[: error.col - 1])
        text += f"\n{gutter}{code}\n{' ' * (len(gutter) - 2)}| {pad}^"
    return text


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="miniml", description="Compile a MiniML program to Python.")
    ap.add_argument("source", type=Path, help="MiniML source file (.mml)")
    ap.add_argument("--stage", choices=STAGES, help="stop after this stage and print its output")
    ap.add_argument("-o", "--out", type=Path, help="where to write the generated .py file")
    ap.add_argument("--run", action="store_true", help="run the generated program")
    args = ap.parse_args(argv)
    if args.stage and (args.run or args.out):
        ap.error("--stage cannot be combined with --run or --out")

    try:
        source = args.source.read_text()
    except OSError as e:
        print(f"error: cannot read {args.source}: {e.strerror}", file=sys.stderr)
        return 1

    try:
        output, warnings = compile_source(source, args.stage)
        for warning in warnings:
            print(f"warning: {warning}", file=sys.stderr)
        if args.stage:
            print(output)
            return 0
        out = backend("write")(output, args.out or Path("output") / f"{args.source.stem}.py")
        print(f"Compiled {args.source} -> {out}")
        return backend("run")(out) if args.run else 0
    except CompilerError as e:
        print(format_error(e, source), file=sys.stderr)
        return 1
    except StageUnavailable as e:
        print(f"Backend not ready: {e}", file=sys.stderr)
        return 3
