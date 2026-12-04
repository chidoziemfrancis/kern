import csv
import sys
from dataclasses import dataclass
from pathlib import Path

from miniml.errors import CompilerError, SemanticError
from miniml.frontend.symbol_table import Symbol, SymbolTable
from miniml.nodes import (
    SUPPORTED_MODELS, DataStmt, EvaluateStmt, Expr, FeaturesStmt, ModelStmt,
    Node, Number, PredictStmt, Program, SplitStmt, TargetStmt, TrainStmt,
)

MAX_ROWS = 10_000


@dataclass(frozen=True)
class ParamSpec:
    type: type
    minimum: float
    strict: bool = False  # True: value must be greater than minimum


MODEL_PARAMS: dict[str, dict[str, ParamSpec]] = {
    "DECISION_TREE": {
        "max_depth": ParamSpec(int, 1),
        "min_samples_split": ParamSpec(int, 2),
        "min_samples_leaf": ParamSpec(int, 1),
    },
    "LOGISTIC_REGRESSION": {
        "max_iter": ParamSpec(int, 1),
        "C": ParamSpec(float, 0, strict=True),
    },
}


def evaluate(expr: Expr) -> int | float:
    if isinstance(expr, Number):
        return expr.value
    left, right = evaluate(expr.left), evaluate(expr.right)
    if expr.op == "+":
        return left + right
    if expr.op == "-":
        return left - right
    if expr.op == "*":
        return left * right
    if right == 0:
        raise SemanticError("division by zero", expr.line, expr.col)
    return left / right


def is_number(text: str) -> bool:
    try:
        float(text)
        return True
    except ValueError:
        return False


class Analyzer:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.table = SymbolTable()
        self.declared: dict[str, Node] = {}
        self.data: dict[str, list[str]] | None = None

    def error(self, message: str, node: Node) -> SemanticError:
        return SemanticError(message, node.line, node.col)

    def warn(self, message: str, node: Node) -> None:
        self.table.warnings.append(f"line {node.line}: {message}")

    def run(self, program: Program) -> SymbolTable:
        for stmt in program.statements:
            match stmt:
                case DataStmt():
                    self.visit_data(stmt)
                case FeaturesStmt():
                    self.visit_features(stmt)
                case TargetStmt():
                    self.visit_target(stmt)
                case SplitStmt():
                    self.visit_split(stmt)
                case ModelStmt():
                    self.visit_model(stmt)
                case TrainStmt():
                    self.visit_train(stmt)
                case PredictStmt():
                    self.visit_predict(stmt)
                case EvaluateStmt():
                    self.visit_evaluate(stmt)
        if not self.table.trained:
            self.warn("program never trains a model (no TRAIN)", program)
        return self.table

    # ---- checks shared by several statements ----

    def declare_once(self, keyword: str, node: Node) -> None:
        if keyword in self.declared:
            first = self.declared[keyword].line
            raise self.error(f"{keyword} declared twice (first on line {first})", node)
        self.declared[keyword] = node

    def need_dataset(self, keyword: str, node: Node) -> None:
        if "DATA" not in self.declared:
            raise self.error(f"{keyword} used before DATA; declare the dataset first", node)

    def check_column(self, name: str, node: Node) -> None:
        if self.data is not None and name not in self.data:
            columns = ", ".join(self.data)
            raise self.error(
                f"column '{name}' not found in '{self.table.dataset}' (columns: {columns})", node
            )

    def column_type(self, name: str) -> str:
        if self.data is None:
            return "unknown"
        values = [v for v in self.data[name] if v.strip()]
        return "numeric" if values and all(is_number(v) for v in values) else "text"

    # ---- statements ----

    def visit_data(self, stmt: DataStmt) -> None:
        self.declare_once("DATA", stmt)
        try:
            with open(self.base_dir / stmt.path, newline="", encoding="utf-8-sig") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                rows = [row for _, row in zip(range(MAX_ROWS), reader)]
        except FileNotFoundError:
            self.warn(f"dataset '{stmt.path}' not found; column checks skipped", stmt)
            self.table.define("dataset", Symbol(
                stmt.path, "dataset", "csv", "not found (checked at runtime)", stmt.line))
            return
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            raise self.error(f"cannot read dataset '{stmt.path}': {e}", stmt)

        if not header:
            raise self.error(f"dataset '{stmt.path}' is empty", stmt)
        self.data = {
            name: [row[i] for row in rows if i < len(row)] for i, name in enumerate(header)
        }
        self.table.columns = header
        self.table.define("dataset", Symbol(
            stmt.path, "dataset", "csv", f"{len(header)} columns, {len(rows)} rows", stmt.line))

    def visit_features(self, stmt: FeaturesStmt) -> None:
        self.need_dataset("FEATURES", stmt)
        self.declare_once("FEATURES", stmt)
        for name in stmt.names:
            if f"feature:{name}" in self.table:
                raise self.error(f"feature '{name}' listed twice", stmt)
            self.check_column(name, stmt)
            if name == self.table.target:
                raise self.error(f"'{name}' is the target and cannot also be a feature", stmt)
            kind = self.column_type(name)
            if kind == "text":
                raise self.error(
                    f"feature '{name}' is not numeric; models need numeric features", stmt)
            self.table.define(f"feature:{name}", Symbol(name, "feature", kind, None, stmt.line))

    def visit_target(self, stmt: TargetStmt) -> None:
        self.need_dataset("TARGET", stmt)
        self.declare_once("TARGET", stmt)
        self.check_column(stmt.name, stmt)
        if stmt.name in self.table.features:
            raise self.error(f"'{stmt.name}' is a feature and cannot also be the target", stmt)

        kind, value = self.column_type(stmt.name), None
        if self.data is not None:
            classes = sorted({v for v in self.data[stmt.name] if v.strip()})
            if len(classes) < 2:
                raise self.error(
                    f"target '{stmt.name}' has fewer than two classes; nothing to predict", stmt)
            if kind == "numeric" and not all(float(c).is_integer() for c in classes):
                raise self.error(
                    f"target '{stmt.name}' has continuous values; "
                    "the supported models are classifiers and need categories", stmt)
            shown = ", ".join(classes[:5]) + (", ..." if len(classes) > 5 else "")
            value = f"classes: {shown}"
        self.table.define("target", Symbol(stmt.name, "target", kind, value, stmt.line))

    def visit_split(self, stmt: SplitStmt) -> None:
        self.declare_once("SPLIT", stmt)
        if self.table.trained:
            raise self.error("SPLIT must come before TRAIN", stmt)
        size = evaluate(stmt.test_size)
        if not 0 < size < 1:
            raise self.error(f"SPLIT must be between 0 and 1, got {size}", stmt)
        self.table.define("split", Symbol(
            "test_size", "split", type(size).__name__, stmt.test_size, stmt.line))

    def visit_model(self, stmt: ModelStmt) -> None:
        self.declare_once("MODEL", stmt)
        if stmt.name not in SUPPORTED_MODELS:
            supported = ", ".join(SUPPORTED_MODELS)
            raise self.error(f"unsupported model '{stmt.name}' (supported: {supported})", stmt)
        module, cls = SUPPORTED_MODELS[stmt.name]
        self.table.define("model", Symbol(
            stmt.name, "model", "classifier", f"{module}.{cls}", stmt.line))

        specs = MODEL_PARAMS.get(stmt.name, {})
        for name, expr in stmt.params.items():
            spec = specs.get(name)
            if spec is None:
                allowed = ", ".join(specs) or "none"
                raise self.error(
                    f"unknown parameter '{name}' for {stmt.name} (allowed: {allowed})", stmt)
            value = evaluate(expr)
            if spec.type is int and not float(value).is_integer():
                raise self.error(f"'{name}' must be a whole number, got {value}", stmt)
            if value < spec.minimum or (spec.strict and value == spec.minimum):
                sign = ">" if spec.strict else ">="
                raise self.error(f"'{name}' must be {sign} {spec.minimum}, got {value}", stmt)
            self.table.define(f"param:{name}", Symbol(
                name, "param", spec.type.__name__, expr, stmt.line))

    def visit_train(self, stmt: TrainStmt) -> None:
        missing = [k for k in ("DATA", "FEATURES", "TARGET", "MODEL") if k not in self.declared]
        if missing:
            raise self.error(f"TRAIN needs {', '.join(missing)} declared first", stmt)
        if self.table.trained:
            self.warn("repeated TRAIN has no effect", stmt)
        self.table.trained = True

    def visit_predict(self, stmt: PredictStmt) -> None:
        if not self.table.trained:
            raise self.error("PREDICT used before TRAIN", stmt)
        if self.table.predicted:
            self.warn("repeated PREDICT has no effect", stmt)
        self.table.predicted = True

    def visit_evaluate(self, stmt: EvaluateStmt) -> None:
        if not self.table.predicted:
            raise self.error("EVALUATE used before PREDICT", stmt)
        if "EVALUATE" in self.declared:
            self.warn("repeated EVALUATE has no effect", stmt)
        self.declared["EVALUATE"] = stmt


def analyze(program: Program, base_dir: Path | None = None) -> SymbolTable:
    return Analyzer(base_dir or Path.cwd()).run(program)


def main(argv: list[str]) -> int:
    from miniml.frontend.lexer import tokenize
    from miniml.frontend.parser import parse

    if len(argv) != 1:
        print("usage: python -m miniml.frontend.semantic <file.mml>", file=sys.stderr)
        return 2
    try:
        table = analyze(parse(tokenize(open(argv[0]).read())))
    except CompilerError as e:
        print(e, file=sys.stderr)
        return 1
    print(table.dump())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
